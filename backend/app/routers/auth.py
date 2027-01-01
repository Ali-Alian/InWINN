from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import secrets
from app.database import get_db
from app.language import language_of, say
from app.limits import Limit
from app.models import Project, User
from app.schemas import (
    DeleteAccountRequest, EmailRequest, LanguageUpdate, ProfileUpdate, ResetPasswordRequest, Token, UserCreate, UserResponse, VerifyEmailRequest,
)
from app.utils import send_automated_email
from app.security import get_password_hash, verify_password, create_access_token, get_current_active_user
from app.config import settings

router = APIRouter()

wrong_passwords = Limit(times=10, minutes=15)  # for each email address
account_emails = Limit(times=5, minutes=15)  # for each email address


def find_user(email: str, db: Session):
    """Capital letters make no difference. Two older accounts can differ only in them, then the exact one comes first."""
    return db.query(User).filter(func.lower(User.email) == email.lower()).order_by((User.email == email).desc()).first()


def right_password(user, email: str, password: str) -> bool:
    if wrong_passwords.reached(email.lower()):
        raise HTTPException(status_code=429, detail="Too many wrong passwords. Please try again in 15 minutes.")
    right = bool(user) and verify_password(password, user.hashed_password)
    if right:
        wrong_passwords.forget(email.lower())
    else:
        wrong_passwords.count(email.lower())
    return right


def send_verification(user: User, emails: BackgroundTasks):
    link = f"{settings.FRONTEND_URL}/verify-email?token={user.verification_token}"
    emails.add_task(
        send_automated_email, user.email, say("Verify Your Account", user.language),
        say(
            "Hello {name},\n\nThank you for registering with InWinn Door Designer.\n"
            "Please verify your email address by clicking the link below:\n\n{link}\n\nThank you!",
            user.language, name=user.full_name, link=link,
        ),
    )


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, request: Request, emails: BackgroundTasks, db: Session = Depends(get_db)):
    if find_user(user_data.email, db):
        raise HTTPException(status_code=400, detail="Email already registered")
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    if not user_data.accept_terms or not user_data.accept_privacy:
        raise HTTPException(status_code=400, detail="You must accept terms and conditions")

    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        phone_number=user_data.phone_number,
        language=language_of(request),
        hashed_password=get_password_hash(user_data.password),
        email_verified=False,
        verification_token=secrets.token_urlsafe(32),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # somebody clicked twice
        raise HTTPException(status_code=400, detail="Email already registered")
    db.refresh(user)
    send_verification(user, emails)
    return user


@router.post("/verify-email")
def verify_email(request: VerifyEmailRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.verification_token == request.token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid verification token")
    user.email_verified = True
    user.verification_token = None
    db.commit()
    return {"message": "Email successfully verified"}


@router.post("/resend-verification")
def resend_verification(request: EmailRequest, emails: BackgroundTasks, db: Session = Depends(get_db)):
    user = find_user(request.email, db)
    if user and not user.email_verified and not account_emails.reached(user.email):
        account_emails.count(user.email)
        if not user.verification_token:
            user.verification_token = secrets.token_urlsafe(32)
            db.commit()
        send_verification(user, emails)
    return {"message": "If this account still needs to be verified, the email has been sent again."}


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    email = form_data.username.strip()
    user = find_user(email, db)
    if not right_password(user, email, form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    if settings.EMAIL_VERIFICATION and not user.email_verified:
        # 403 tells the login page to offer the email again
        raise HTTPException(status_code=403, detail="Please verify your email before logging in. Check your inbox.")
    return {"access_token": create_access_token({"sub": user.email}), "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_profile(profile_data: ProfileUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    for field, value in profile_data.model_dump().items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/me/language", response_model=UserResponse)
def update_language(choice: LanguageUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """The website shows this language on every device, and emails are written in it."""
    current_user.language = choice.language
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/delete-account")
def delete_account(request: DeleteAccountRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    """Deletes the customer's own account. InWinn keeps only the approved requests, because it has to make those doors."""
    if current_user.is_admin:
        raise HTTPException(status_code=403, detail="An admin account cannot be deleted here")
    if not right_password(current_user, current_user.email, request.password):
        raise HTTPException(status_code=400, detail="The password is not correct")

    db.query(Project).filter(Project.user_id == current_user.id).with_for_update().all()  # InWinn can't approve one in this moment
    db.query(Project).filter(Project.user_id == current_user.id, Project.status != "approved").delete()
    if db.query(Project).filter(Project.user_id == current_user.id).count() == 0:
        db.delete(current_user)
    else:
        # A request always belongs to an account, so an empty one stays behind
        current_user.email = f"deleted-{current_user.id}@deleted.invalid"
        current_user.full_name = "Deleted account"
        current_user.hashed_password = get_password_hash(secrets.token_urlsafe(32))
        current_user.phone_number = current_user.company_name = current_user.default_delivery_address = None
        current_user.reset_token = current_user.reset_token_expires = current_user.verification_token = None
        current_user.is_active = False
    db.commit()
    return {"message": "Your account has been deleted."}


@router.post("/forgot-password")
def forgot_password(request: EmailRequest, emails: BackgroundTasks, db: Session = Depends(get_db)):
    user = find_user(request.email, db)
    if user and not account_emails.reached(user.email):
        account_emails.count(user.email)
        user.reset_token = secrets.token_urlsafe(32)
        user.reset_token_expires = datetime.now(timezone.utc) + timedelta(hours=1)
        db.commit()
        link = f"{settings.FRONTEND_URL}/reset-password?token={user.reset_token}"
        emails.add_task(
            send_automated_email, user.email, say("Password Reset Request", user.language),
            say(
                "Hello,\n\nPlease click the link below to reset your password:\n{link}\n\n"
                "The link works for one hour. If you did not request this, please ignore this email.",
                user.language, link=link,
            ),
        )
    return {"message": "If an account exists, a reset link has been sent to your email."}


@router.post("/reset-password")
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.reset_token == request.token).first()
    if not user or user.reset_token_expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    if request.new_password != request.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    user.hashed_password = get_password_hash(request.new_password)
    user.reset_token = None
    user.reset_token_expires = None
    db.commit()
    wrong_passwords.forget(user.email.lower())
    return {"message": "Password successfully reset."}
