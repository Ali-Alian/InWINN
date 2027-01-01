from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Project, User
from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse
from app.security import get_current_active_user

router = APIRouter()

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(project: ProjectCreate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if db.query(Project).filter(Project.user_id == current_user.id).count() >= 10:
        raise HTTPException(status_code=400, detail="Maximum 10 projects allowed per user.")
    project_data = project.dict()
    if not project_data.get('name') or project_data['name'].strip() == '':
        project_data['name'] = f"{project_data.get('company_name', 'Project')} - Door Design"
    db_project = Project(**project_data, user_id=current_user.id, status='pending')
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/", response_model=List[ProjectResponse])
async def get_projects(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return db.query(Project).filter(Project.user_id == current_user.id).order_by(Project.id).all()

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(project_id: int, project_update: ProjectUpdate, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    if project.status != 'pending': raise HTTPException(status_code=400, detail="Only pending projects can be modified.")
    
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project

@router.patch("/{project_id}/cancel", response_model=ProjectResponse)
async def cancel_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    if project.status != 'pending': raise HTTPException(status_code=400, detail="Only pending projects can be cancelled.")
    
    project.status = "cancelled"
    db.commit()
    db.refresh(project)
    return project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
    return None