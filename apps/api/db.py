"""
Database setup and models for LIRA
Uses SQLite with SQLAlchemy for persistence
"""

from datetime import datetime
from typing import Generator, Optional

from sqlalchemy import Column, String, Text, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

# Database URL - SQLite file in the api directory
DATABASE_URL = "sqlite:///./lira.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Needed for SQLite
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class Run(Base):
    """
    Represents a processed interview run
    
    Stores metadata, transcript, and insights for each interview
    """
    __tablename__ = "runs"
    
    # Primary key - same as run_id used in the app
    id = Column(String, primary_key=True, index=True)
    
    # Metadata
    filename = Column(String, nullable=False)
    language = Column(String, nullable=False)  # "en" or "es"
    status = Column(String, nullable=False)  # "uploading", "transcribing", "analyzing", "complete", "error"
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Audio file path (for replay)
    audio_path = Column(String, nullable=True)
    
    # JSON data (stored as text)
    transcript_json = Column(Text, nullable=True)
    insights_json = Column(Text, nullable=True)
    
    # Error message (if any)
    error_message = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<Run(id={self.id}, filename={self.filename}, status={self.status})>"


def create_tables():
    """
    Create all tables in the database
    Should be called on application startup
    """
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for FastAPI endpoints to get a database session
    
    Usage:
        @app.get("/example")
        def example(db: Session = Depends(get_db)):
            # use db here
            pass
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

