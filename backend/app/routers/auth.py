from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from pathlib import Path
import json
import traceback
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse, Token
from app.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_active_user,
    get_current_admin_user
)
from app.config import settings

router = APIRouter()

# #region agent log
LOG_PATH = Path("/.cursor/debug.log")
def log_debug(location, message, data, hypothesis_id):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "id": f"log_{hash(location)}_{hash(message)}",
                "timestamp": __import__("time").time() * 1000,
                "location": location,
                "message": message,
                "data": data,
                "sessionId": "debug-session",
                "runId": "run1",
                "hypothesisId": hypothesis_id
            }) + "\n")
    except: pass
# #endregion agent log

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # #region agent log
    log_debug("auth.py:52", "Register endpoint called", {
        "email": user_data.email,
        "full_name": user_data.full_name,
        "has_phone": bool(user_data.phone_number),
        "accept_terms": user_data.accept_terms,
        "accept_privacy": user_data.accept_privacy,
        "passwords_match": user_data.password == user_data.confirm_password
    }, "A")
    # #endregion agent log
    
    try:
        # Check if user already exists
        # #region agent log
        log_debug("auth.py:65", "Checking if user exists", {"email": user_data.email}, "B")
        # #endregion agent log
        db_user = db.query(User).filter(User.email == user_data.email).first()
        if db_user:
            # #region agent log
            log_debug("auth.py:69", "User already exists", {"email": user_data.email}, "B")
            # #endregion agent log
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Validate password confirmation
        # #region agent log
        log_debug("auth.py:77", "Validating password match", {"passwords_match": user_data.password == user_data.confirm_password}, "C")
        # #endregion agent log
        if user_data.password != user_data.confirm_password:
            # #region agent log
            log_debug("auth.py:80", "Passwords do not match", {}, "C")
            # #endregion agent log
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Passwords do not match"
            )
        
        # Validate terms acceptance
        # #region agent log
        log_debug("auth.py:88", "Validating terms acceptance", {
            "accept_terms": user_data.accept_terms,
            "accept_privacy": user_data.accept_privacy
        }, "D")
        # #endregion agent log
        if not user_data.accept_terms or not user_data.accept_privacy:
            # #region agent log
            log_debug("auth.py:93", "Terms not accepted", {}, "D")
            # #endregion agent log
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You must accept terms and conditions and privacy policy"
            )
        
        # Create new user
        # #region agent log
        log_debug("auth.py:101", "Creating user", {"email": user_data.email}, "E")
        # #endregion agent log
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            phone_number=user_data.phone_number,
            hashed_password=hashed_password
        )
        db.add(db_user)
        # #region agent log
        log_debug("auth.py:111", "Before commit", {}, "E")
        # #endregion agent log
        db.commit()
        db.refresh(db_user)
        # #region agent log
        log_debug("auth.py:115", "User created successfully", {"user_id": db_user.id}, "E")
        # #endregion agent log
        return db_user
    except HTTPException as e:
        # #region agent log
        log_debug("auth.py:119", "HTTPException raised", {
            "status_code": e.status_code,
            "detail": str(e.detail)
        }, "F")
        # #endregion agent log
        raise
    except Exception as e:
        # #region agent log
        log_debug("auth.py:125", "Unexpected exception", {
            "error": str(e),
            "error_type": type(e).__name__,
            "traceback": traceback.format_exc()
        }, "F")
        # #endregion agent log
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user



