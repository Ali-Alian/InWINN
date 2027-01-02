from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Wood
from app.schemas import WoodCreate, WoodResponse
from app.security import get_current_active_user, get_current_admin_user

router = APIRouter()

@router.get("/", response_model=List[WoodResponse])
def get_woods(
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    woods = db.query(Wood).filter(Wood.is_active == True).order_by(Wood.texture_url.startswith("#"), Wood.id).all()  # wood first, then plain colors
    return woods

@router.post("/", response_model=WoodResponse, status_code=status.HTTP_201_CREATED)
def create_wood(
    wood: WoodCreate,
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    db_wood = Wood(**wood.dict())
    db.add(db_wood)
    db.commit()
    db.refresh(db_wood)
    return db_wood

@router.delete("/{wood_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_wood(
    wood_id: int,
    current_user = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    wood = db.query(Wood).filter(Wood.id == wood_id, Wood.is_active == True).first()
    if not wood:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wood not found"
        )
    wood.is_active = False  # only hidden, because requests that were already sent use it
    db.commit()
    return None
