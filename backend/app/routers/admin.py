from fastapi import APIRouter, Depends, HTTPException, status
from app.security import get_current_user
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models import User, Project, Wood, DoorDesign, FrameDesign, Model3D
from app.schemas import UserResponse, ProjectResponse, WoodResponse, DoorDesignResponse, FrameDesignResponse, Model3DResponse
from app.security import get_current_admin_user
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

# Statistics schema
class AdminStats(BaseModel):
    total_users: int
    total_projects: int
    active_users: int
    total_woods: int
    total_door_designs: int
    total_frame_designs: int
    total_models: int

# Get admin statistics
@router.get("/stats", response_model=AdminStats)
async def get_admin_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    total_users = db.query(func.count(User.id)).scalar()
    total_projects = db.query(func.count(Project.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.is_active == True).scalar()
    total_woods = db.query(func.count(Wood.id)).scalar()
    total_door_designs = db.query(func.count(DoorDesign.id)).scalar()
    total_frame_designs = db.query(func.count(FrameDesign.id)).scalar()
    total_models = db.query(func.count(Model3D.id)).scalar()
    
    return AdminStats(
        total_users=total_users or 0,
        total_projects=total_projects or 0,
        active_users=active_users or 0,
        total_woods=total_woods or 0,
        total_door_designs=total_door_designs or 0,
        total_frame_designs=total_frame_designs or 0,
        total_models=total_models or 0
    )

# Get all users
@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    users = db.query(User).all()
    return users

# Get all projects with user info
class ProjectWithUser(BaseModel):
    id: int
    name: str
    user_id: int
    user_email: str
    user_name: str
    
    # Door and Frame Specs
    door_width: float
    door_height: float
    door_thickness: Optional[float] = None
    door_color_url: Optional[str] = None
    frame_color_url: Optional[str] = None
    door_design_id: Optional[int] = None
    frame_design_id: Optional[int] = None
    
    # Client Details
    company_name: Optional[str] = None
    client_full_name: Optional[str] = None
    client_phone: Optional[str] = None
    
    # Logistics
    quantity: Optional[int] = 1
    delivery_method: Optional[str] = "pickup"
    delivery_address: Optional[str] = None
    
    # Status
    status: Optional[str] = "pending"
    rejection_reason: Optional[str] = None
    approved_at: Optional[datetime] = None
    
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.get("/projects", response_model=List[ProjectWithUser])
async def get_all_projects(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    projects = db.query(Project).join(User).all()
    result = []
    for project in projects:
        result.append(ProjectWithUser(
            id=project.id,
            name=project.name,
            user_id=project.user_id,
            user_email=project.user.email,
            user_name=project.user.full_name,
            
            # Specs
            door_width=project.door_width,
            door_height=project.door_height,
            door_thickness=project.door_thickness,
            door_color_url=project.door_color_url,
            frame_color_url=project.frame_color_url,
            door_design_id=project.door_design_id,
            frame_design_id=project.frame_design_id,
            
            # Client Details
            company_name=project.company_name,
            client_full_name=project.client_full_name,
            client_phone=project.client_phone,
            
            # Logistics
            quantity=project.quantity,
            delivery_method=project.delivery_method,
            delivery_address=project.delivery_address,
            
            # Status
            status=project.status,
            rejection_reason=project.rejection_reason,
            approved_at=project.approved_at,
            
            created_at=project.created_at
        ))
    return result

# Delete user
@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if user.is_admin and user.id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete another admin user"
        )
    db.delete(user)
    db.commit()
    return None

# Toggle user active status
@router.patch("/users/{user_id}/toggle-active", response_model=UserResponse)
async def toggle_user_active(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if user.is_admin and user.id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot deactivate another admin user"
        )
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user

@router.post("/make-first-admin")
async def make_first_admin(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Makes the current user an admin IF there are no other admins.
    This is a one-time setup endpoint.
    """
    admin_count = db.query(func.count(User.id)).filter(User.is_admin == True).scalar()
    
    if admin_count > 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="An admin already exists. Contact existing admin for permissions."
        )
    
    current_user.is_admin = True
    db.commit()
    db.refresh(current_user)
    
    return {
        "message": "You are now an admin!",
        "user": {
            "id": current_user.id,
            "email": current_user.email,
            "is_admin": current_user.is_admin
        }
    }