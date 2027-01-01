import re
from pydantic import model_validator
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    LOGIN_DAYS: int = 7  # after that, people log in again
    ASSETS_DIR: str = "./assets"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    
    # Email Settings (Uppercase perfectly matches your .env file)
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 465
    SMTP_EMAIL: str = "test@example.com"
    SMTP_PASSWORD: str = "password"
    
    REQUESTS_EMAIL: str = ""  # InWinn's address for news about requests. Empty: no such emails

    FRONTEND_URL: str = "http://localhost:5173"
    EMAIL_VERIFICATION: bool = True  # False: log in without opening the link in the email first
    @property
    def ALLOWED_ORIGINS_LIST(self) -> List[str]:
        """The websites that may use the API. Our own website is always one of them."""
        return [origin.strip().rstrip("/") for origin in [*self.ALLOWED_ORIGINS.split(","), self.FRONTEND_URL] if origin.strip()]

    @model_validator(mode="after")
    def live_needs_a_secret_key(self):
        """Whoever can guess this key can log in as anybody. Older ones were readable or public, so the live website refuses them."""
        if self.FRONTEND_URL.startswith("https://") and not re.fullmatch("[0-9a-f]{64}", self.SECRET_KEY):
            raise ValueError("SECRET_KEY is not safe. Make a new one with: openssl rand -hex 32")
        return self

    class Config:
        env_file = ".env"
        extra = "ignore"  # This prevents the app from crashing if it finds extra environment variables
        hide_input_in_errors = True  # an error message must not show the passwords

settings = Settings()
