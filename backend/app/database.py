from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

# Some hosts write "postgres://", but SQLAlchemy needs "postgresql://"
engine = create_engine(settings.DATABASE_URL.replace("postgres://", "postgresql://", 1))

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
