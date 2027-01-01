from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ASSETS_DIR: str = "./assets"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    
    # Email Settings (Uppercase perfectly matches your .env file)
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 465
    SMTP_EMAIL: str = "test@example.com"
    SMTP_PASSWORD: str = "password"
    
    FRONTEND_URL: str = "http://localhost:5173"
    EMAIL_VERIFICATION: bool = True  # False: log in without opening the link in the email first
    @property
    def ALLOWED_ORIGINS_LIST(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # This prevents the app from crashing if it finds extra environment variables

settings = Settings()