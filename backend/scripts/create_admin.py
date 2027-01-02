import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import User
from app.security import get_password_hash

def create_admin():
    db = SessionLocal()
    try:
        print("Create Admin User")
        print("-" * 20)
        
        email = input("Enter admin email: ").strip().lower()
        
        if db.query(User).filter(User.email == email).first():
            print("Error: User with this email already exists.")
            return

        name = input("Enter admin full name: ")
        password = input("Enter admin password: ")
        
        admin_user = User(
            email=email,
            full_name=name,
            hashed_password=get_password_hash(password),
            is_admin=True,
            is_active=True,
            email_verified=True
        )
        
        db.add(admin_user)
        db.commit()
        print(f"Success! Admin user {email} created.")
        print("You can now log in and access the admin panel.")
        
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()