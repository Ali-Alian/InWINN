from fastapi import APIRouter, BackgroundTasks, Body, Depends, HTTPException, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.orm import Session, selectinload
from typing import List
from app.config import settings
from app.database import get_db
from app.models import DoorDesign, FrameDesign, Model3D, Project, User, Wood, color_name
from app.schemas import ProjectCreate, ProjectResponse
from app.security import get_current_active_user
from app.utils import send_automated_email

router = APIRouter()

# The standard sizes in meters, the same as in frontend/src/doorSizes.js
SIZES = {
    "door_width": (0.7, 0.8, 0.9, 1),
    "door_height": (2, 2.1, 2.2),
    "door_thickness": (0.04, 0.045, 0.05),
    "frame_thickness": (0.1, 0.15, 0.2),
}
CATALOG = {"door_design_id": DoorDesign, "frame_design_id": FrameDesign, "model_3d_id": Model3D, "wood_id": Wood}


def checked(request: ProjectCreate, db: Session, saved: dict = {}) -> dict:
    """The values to store, if InWinn can make this door.

    An older request may keep a size, design or color that is no longer offered, so only
    values that differ from the saved ones are checked.
    """
    values = request.model_dump()
    values["name"] = values["name"] or f"{request.company_name} Door Design"[:255]
    changed = {field: value for field, value in values.items() if field not in saved or saved[field] != value}

    def refuse(field):
        raise HTTPException(status_code=400, detail=f"This {field.replace('_', ' ')} is not available.")

    for field, color in [("door_color_url", "door color"), ("frame_color_url", "frame color")]:
        if field in changed:
            wood = db.query(Wood).filter(Wood.texture_url == changed[field], Wood.is_active == True).first()
            if not wood:
                refuse(color)
            if field == "door_color_url":
                values["wood_id"] = changed["wood_id"] = wood.id
    for field, sizes in SIZES.items():
        if field in changed and changed[field] not in sizes:
            refuse(field)
    for field, table in CATALOG.items():
        if changed.get(field) is not None and not db.query(table).filter(table.id == changed[field], table.is_active == True).first():
            refuse(field.removesuffix("_id"))
    return values


def visible_requests(user: User, db: Session):
    """The customer's list, without the requests that the customer deleted."""
    return db.query(Project).filter(Project.user_id == user.id, Project.hidden_by_customer == False)


def own_request(project_id: int, user: User, db: Session, lock: bool = False) -> Project:
    """With lock=True, InWinn can't answer a request in the moment in which the customer changes it."""
    query = visible_requests(user, db).filter(Project.id == project_id)
    project = (query.with_for_update() if lock else query).first()
    if not project:
        raise HTTPException(status_code=404, detail="Request not found")
    return project


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate, emails: BackgroundTasks, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db.query(User).filter(User.id == current_user.id).with_for_update().one()  # two requests at once are counted one after the other
    if visible_requests(current_user, db).count() >= 10:
        raise HTTPException(status_code=400, detail="Maximum 10 requests allowed per account.")
    db_project = Project(**checked(project, db), user_id=current_user.id, status="pending")
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    if settings.REQUESTS_EMAIL:
        emails.add_task(
            send_automated_email, settings.REQUESTS_EMAIL, f"New request: #{db_project.id}",
            f"{db_project.company_name} sent a new request.\n\n"
            f"Request: #{db_project.id} ({db_project.name})\n"
            f"Contact: {db_project.client_full_name}, {db_project.client_phone}\n"
            f"Door: {db_project.door_design.name}, {color_name(db_project.door_color, db_project.door_color_url)}\n"
            f"Quantity: {db_project.quantity}\n\n"
            f"Answer it in the admin panel:\n{settings.FRONTEND_URL}/admin",
        )
    return db_project


@router.get("/", response_model=List[ProjectResponse])
def get_projects(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return visible_requests(current_user, db).order_by(Project.id).options(
        selectinload(Project.door_design), selectinload(Project.door_color), selectinload(Project.frame_color),
    ).all()


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return own_request(project_id, current_user, db)


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, changes: dict = Body(), current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Changes only the values that are sent. The result has to be a complete, correct request."""
    project = own_request(project_id, current_user, db, lock=True)
    if project.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be modified.")
    saved = {field: getattr(project, field) for field in ProjectCreate.model_fields}
    try:
        request = ProjectCreate(**{**saved, **changes})
    except ValidationError as error:
        raise RequestValidationError(error.errors())
    for field, value in checked(request, db, saved).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


@router.patch("/{project_id}/cancel", response_model=ProjectResponse)
def cancel_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = own_request(project_id, current_user, db, lock=True)
    if project.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be cancelled.")
    project.status = "cancelled"
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Only hides the request from the customer, because InWinn keeps the record."""
    project = own_request(project_id, current_user, db, lock=True)
    if project.status == "pending":
        project.status = "cancelled"  # InWinn should not work on it any more
    project.hidden_by_customer = True
    db.commit()
