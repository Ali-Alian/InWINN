from fastapi import APIRouter, Depends, HTTPException, status
from app.security import get_current_user, get_current_admin_user
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from app.database import get_db
from app.models import User, Project, Wood, DoorDesign, FrameDesign, Model3D
from app.schemas import UserResponse, ProjectWithUser, PaginatedProjects
from app.utils import send_automated_email

router = APIRouter()

class AdminStats(BaseModel):
    total_users: int
    total_projects: int
    active_users: int
    total_woods: int
    total_door_designs: int
    total_frame_designs: int
    total_models: int

class ProjectStatusUpdate(BaseModel):
    status: str
    comment: Optional[str] = None

@router.get("/stats", response_model=AdminStats)
async def get_admin_stats(current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    return AdminStats(
        total_users=db.query(func.count(User.id)).scalar() or 0,
        total_projects=db.query(func.count(Project.id)).scalar() or 0,
        active_users=db.query(func.count(User.id)).filter(User.is_active == True).scalar() or 0,
        total_woods=db.query(func.count(Wood.id)).filter(Wood.is_active == True).scalar() or 0,
        total_door_designs=db.query(func.count(DoorDesign.id)).scalar() or 0,
        total_frame_designs=db.query(func.count(FrameDesign.id)).scalar() or 0,
        total_models=db.query(func.count(Model3D.id)).scalar() or 0
    )

@router.get("/users", response_model=List[UserResponse])
async def get_all_users(current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    return db.query(User).all()

@router.get("/projects", response_model=PaginatedProjects)
async def get_all_projects(
    skip: int = 0, 
    limit: int = 20, 
    current_user: User = Depends(get_current_admin_user), 
    db: Session = Depends(get_db)
):
    total = db.query(Project).count()
    projects = db.query(Project).order_by(Project.created_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for project in projects:
        # Manually construct the dictionary to prevent Pydantic validation crashes
        proj_dict = {column.name: getattr(project, column.name) for column in project.__table__.columns}
        proj_dict["user_email"] = project.user.email
        proj_dict["user_name"] = project.user.full_name
        result.append(ProjectWithUser(**proj_dict))
        
    return {"total": total, "items": result}

@router.patch("/projects/{project_id}/status", response_model=ProjectWithUser)
async def update_project_status(
    project_id: int,
    status_update: ProjectStatusUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project.status = status_update.status
    project.rejection_reason = status_update.comment
    
    if status_update.status == 'approved':
        project.approved_at = datetime.utcnow()
    else:
        project.approved_at = None

    db.commit()
    db.refresh(project)
    
    # Send Automated Email Notification
    status_msg = "approved for production" if status_update.status == 'approved' else "rejected"
    email_body = f"Hello {project.user.full_name},\n\nYour order #{project.id} ({project.name}) has been {status_msg}.\n\n"
    if status_update.comment:
        email_body += f"Admin Comment: {status_update.comment}\n"
    send_automated_email(project.user.email, f"Order Update: #{project.id}", email_body)

    # Reconstruct the response data
    proj_dict = {column.name: getattr(project, column.name) for column in project.__table__.columns}
    proj_dict["user_email"] = project.user.email
    proj_dict["user_name"] = project.user.full_name
    return ProjectWithUser(**proj_dict)

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    if user.is_admin and user.id != current_user.id: raise HTTPException(status_code=403, detail="Cannot delete another admin")
    db.delete(user)
    db.commit()
    return None

@router.patch("/users/{user_id}/toggle-active", response_model=UserResponse)
async def toggle_user_active(user_id: int, current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    if user.is_admin and user.id != current_user.id: raise HTTPException(status_code=403, detail="Cannot deactivate admin")
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user

@router.post("/make-first-admin")
async def make_first_admin(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if db.query(func.count(User.id)).filter(User.is_admin == True).scalar() > 0:
        raise HTTPException(status_code=403, detail="An admin already exists.")
    current_user.is_admin = True
    db.commit()
    db.refresh(current_user)
    return {"message": "You are now an admin!", "user": {"id": current_user.id, "email": current_user.email, "is_admin": current_user.is_admin}}