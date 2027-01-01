from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import DoorDesign, FrameDesign
from app.schemas import (
    DoorDesignCreate, DoorDesignResponse,
    FrameDesignCreate, FrameDesignResponse
)
from app.security import get_current_active_user, get_current_admin_user

router = APIRouter()

# Door Designs
@router.get("/door", response_model=List[DoorDesignResponse])
async def get_door_designs(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    designs = db.query(DoorDesign).filter(DoorDesign.is_active == True).order_by(DoorDesign.id).all()
    return designs

@router.post("/door", response_model=DoorDesignResponse)
async def create_door_design(
    design: DoorDesignCreate,
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    db_design = DoorDesign(**design.dict())
    db.add(db_design)
    db.commit()
    db.refresh(db_design)
    return db_design

# Frame Designs
@router.get("/frame", response_model=List[FrameDesignResponse])
async def get_frame_designs(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    designs = db.query(FrameDesign).filter(FrameDesign.is_active == True).all()
    return designs

@router.post("/frame", response_model=FrameDesignResponse)
async def create_frame_design(
    design: FrameDesignCreate,
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    db_design = FrameDesign(**design.dict())
    db.add(db_design)
    db.commit()
    db.refresh(db_design)
    return db_design







