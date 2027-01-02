from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func
from typing import Literal, Optional
from datetime import datetime, timezone
from pydantic import BaseModel
from app.language import say
from app.security import get_current_admin_user
from app.database import get_db
from app.models import User, Project, Wood, DoorDesign, FrameDesign, Model3D
from app.schemas import PaginatedProjects, PaginatedUsers, ProjectStatusUpdate, ProjectWithUser, UserResponse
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

@router.get("/stats", response_model=AdminStats)
def get_admin_stats(current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    return AdminStats(
        total_users=db.query(func.count(User.id)).scalar() or 0,
        total_projects=db.query(func.count(Project.id)).scalar() or 0,
        active_users=db.query(func.count(User.id)).filter(User.is_active == True).scalar() or 0,
        total_woods=db.query(func.count(Wood.id)).filter(Wood.is_active == True).scalar() or 0,
        total_door_designs=db.query(func.count(DoorDesign.id)).scalar() or 0,
        total_frame_designs=db.query(func.count(FrameDesign.id)).scalar() or 0,
        total_models=db.query(func.count(Model3D.id)).scalar() or 0
    )

@router.get("/users", response_model=PaginatedUsers)
def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    return {"total": db.query(User).count(), "items": db.query(User).order_by(User.id.desc()).offset(skip).limit(limit).all()}

@router.get("/projects", response_model=PaginatedProjects)
def get_all_projects(
    status: Optional[Literal["pending", "approved", "rejected", "cancelled"]] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_admin_user), 
    db: Session = Depends(get_db)
):
    projects = db.query(Project)
    if status:
        projects = projects.filter(Project.status == status)
    page = projects.order_by(Project.id.desc()).offset(skip).limit(limit).options(
        selectinload(Project.user), selectinload(Project.door_design),
        selectinload(Project.door_color), selectinload(Project.frame_color),
    )
    return {"total": projects.count(), "items": page.all()}

@router.patch("/projects/{project_id}/status", response_model=ProjectWithUser)
def update_project_status(
    project_id: int,
    answer: ProjectStatusUpdate,
    emails: BackgroundTasks,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).with_for_update().first()
    if not project:
        raise HTTPException(status_code=404, detail="Request not found")
    if project.status != "pending":
        raise HTTPException(status_code=409, detail=f"This request is already {project.status}.")

    project.status = answer.status
    project.rejection_reason = answer.comment or None
    if answer.status == "approved":
        project.approved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(project)

    language, approved = project.user.language, answer.status == "approved"
    text = say("Hello {name},", language, name=project.user.full_name) + "\n\n"
    text += say(
        "Your request #{number} ({name}) has been approved for production." if approved else "Your request #{number} ({name}) has been rejected.",
        language, number=project.id, name=project.name,
    ) + "\n"
    if answer.comment:
        text += "\n" + say("Comment: {text}" if approved else "Reason: {text}", language, text=answer.comment) + "\n"
    subject = say("Your request #{number}: approved" if approved else "Your request #{number}: rejected", language, number=project.id)
    emails.add_task(send_automated_email, project.user.email, subject, text)
    return project

def customer(user_id: int, db: Session) -> User:
    """Admins can't be changed here, not even by themselves, so that InWinn never locks itself out."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_admin:
        raise HTTPException(status_code=403, detail="An admin account cannot be changed here")
    return user

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    user = customer(user_id, db)
    if user.projects:
        raise HTTPException(status_code=400, detail="This customer has sent requests, so the account cannot be deleted. Please deactivate it instead.")
    db.delete(user)
    db.commit()

@router.patch("/users/{user_id}/toggle-active", response_model=UserResponse)
def toggle_user_active(user_id: int, current_user: User = Depends(get_current_admin_user), db: Session = Depends(get_db)):
    user = customer(user_id, db)
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user
