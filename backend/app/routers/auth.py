from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
import secrets
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse, Token, ProfileUpdate, ForgotPasswordRequest, ResetPasswordRequest, VerifyEmailRequest
from app.utils import send_automated_email
from app.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_active_user,
    get_current_admin_user
)
from app.config import settings

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        db_user = db.query(User).filter(User.email == user_data.email).first()
        if db_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        
        if user_data.password != user_data.confirm_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")
        
        if not user_data.accept_terms or not user_data.accept_privacy:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You must accept terms and conditions")
        
        hashed_password = get_password_hash(user_data.password)
        token = secrets.token_urlsafe(32)
        
        db_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            phone_number=user_data.phone_number,
            hashed_password=hashed_password,
            email_verified=False,
            verification_token=token
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        # Send verification email (non-blocking - don't fail registration if email fails)
        try:
            verify_link = f"{settings.FRONTEND_URL}/verify-email?token={token}"  # FIXED: was /reset-password
            email_body = f"Hello {user_data.full_name},\n\nThank you for registering with Door Designer.\nPlease verify your email address by clicking the link below:\n\n{verify_link}\n\nThank you!"
            send_automated_email(user_data.email, "Verify Your Account", email_body)
        except Exception as email_error:
            # Log error but don't block registration
            print(f"Warning: Failed to send verification email to {user_data.email}: {email_error}")
        
        return db_user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Registration failed: {str(e)}")

@router.post("/verify-email")
async def verify_email(request: VerifyEmailRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.verification_token == request.token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid verification token")
    
    user.email_verified = True
    user.verification_token = None
    db.commit()
    return {"message": "Email successfully verified"}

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
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    
    if settings.EMAIL_VERIFICATION and not user.email_verified:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please verify your email before logging in. Check your inbox.")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.put("/me", response_model=UserResponse)
async def update_profile(profile_data: ProfileUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    current_user.full_name = profile_data.full_name
    current_user.phone_number = profile_data.phone_number
    current_user.company_name = profile_data.company_name
    current_user.default_delivery_address = profile_data.default_delivery_address
    db.commit()
    db.refresh(current_user)
    return current_user

@router.post("/forgot-password")
async def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if user:
        token = secrets.token_urlsafe(32)
        user.reset_token = token
        user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
        db.commit()
        
        # Send password reset email (non-blocking)
        try:
            reset_link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
            email_body = f"Hello,\n\nPlease click the link below to reset your password:\n{reset_link}\n\nIf you did not request this, please ignore this email."
            send_automated_email(user.email, "Password Reset Request", email_body)
        except Exception as email_error:
            print(f"Warning: Failed to send password reset email to {user.email}: {email_error}")
        
    return {"message": "If an account exists, a reset link has been sent to your email."}

@router.post("/reset-password")
async def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.reset_token == request.token).first()
    if not user or user.reset_token_expires < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token")
    if request.new_password != request.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")
    
    user.hashed_password = get_password_hash(request.new_password)
    user.reset_token = None
    user.reset_token_expires = None
    db.commit()
    return {"message": "Password successfully reset."}