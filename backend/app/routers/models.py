from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Model3D
from app.schemas import Model3DCreate, Model3DResponse
from app.security import get_current_active_user, get_current_admin_user

router = APIRouter()

@router.get("/", response_model=List[Model3DResponse])
async def get_models(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    models = db.query(Model3D).filter(Model3D.is_active == True).all()
    return models

@router.post("/", response_model=Model3DResponse)
async def create_model(
    model: Model3DCreate,
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    db_model = Model3D(**model.dict())
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model







