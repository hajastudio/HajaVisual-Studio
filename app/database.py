from sqlmodel import SQLModel, create_engine, Session
from typing import Generator
import os

# Database configuration - use PostgreSQL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

# Create engine with proper configuration
if "postgresql" in DATABASE_URL or "postgres" in DATABASE_URL:
    engine = create_engine(DATABASE_URL, echo=True)
else:
    # Fallback to SQLite
    engine = create_engine(
        DATABASE_URL,
        echo=True,
        connect_args={"check_same_thread": False}
    )


def create_db_and_tables():
    """Create database and tables"""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Dependency to get database session"""
    with Session(engine) as session:
        yield session