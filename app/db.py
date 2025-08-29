# app/db.py
# -----------------------------
# Central SQLAlchemy setup: engine, SessionLocal, Declarative Base, get_db().

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from .config import settings

class Base(DeclarativeBase):
    """Base class for ORM models."""
    pass

# Create a DB engine; pool_pre_ping keeps connections fresh
# For SQLite, you may also want: connect_args={"check_same_thread": False}
engine = create_engine(settings.db_url, pool_pre_ping=True, future=True)

# Session factory (no autocommit, no autoflush => explicit control)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

def get_db():
    """FastAPI dependency that yields a DB session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

__all__ = ("engine", "SessionLocal", "Base", "get_db")