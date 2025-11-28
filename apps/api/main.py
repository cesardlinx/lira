"""
LIRA API - FastAPI Backend
Main application entry point
"""

import json
import os
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv
from fastapi import BackgroundTasks, Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from db import create_tables, get_db, Run
from pipeline import run_pipeline
from pydantic import BaseModel

# Load environment variables from .env file
load_dotenv()


# In-memory job storage (for live progress tracking)
JOBS: Dict[str, Dict] = {}

# Upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    print("🚀 LIRA API starting up...")
    print(f"📁 Upload directory: {UPLOAD_DIR.absolute()}")
    
    # Initialize database
    print("🗄️  Initializing database...")
    create_tables()
    print("✅ Database ready")
    
    yield
    print("👋 LIRA API shutting down...")


app = FastAPI(
    title="LIRA API",
    description="Language Intelligence for Recruiter Assessment",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProcessAudioResponse(BaseModel):
    """Response model for audio processing request"""

    run_id: str


class JobStatus(BaseModel):
    """Job status response model"""

    status: str
    progress: str
    transcript: list | None = None
    insights: dict | None = None
    error: str | None = None
    language: str | None = None


class RunListItem(BaseModel):
    """Run list item for history"""

    id: str
    filename: str
    language: str
    status: str
    created_at: datetime


class RunDetail(BaseModel):
    """Full run details with transcript and insights"""

    id: str
    filename: str
    language: str
    status: str
    created_at: datetime
    updated_at: datetime
    audio_path: str | None
    transcript: list | None
    insights: dict | None
    error: str | None


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "LIRA API is running", "version": "1.0.0", "status": "healthy"}


@app.post("/process-audio", response_model=ProcessAudioResponse)
async def process_audio(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    language: str = Form("en"),
    db: Session = Depends(get_db),
):
    """
    Upload audio file and start processing pipeline.

    Returns run_id immediately and processes in background.

    Args:
        file: Audio file to process
        language: Interview language ('en' or 'es'), defaults to 'en'
    """
    # Generate unique run ID
    run_id = str(uuid.uuid4())

    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    # Validate and normalize language
    if language not in ["en", "es"]:
        # Default to English if invalid
        language = "en"

    # Save uploaded file
    file_path = UPLOAD_DIR / f"{run_id}_{file.filename}"

    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Create Run record in database
    db_run = Run(
        id=run_id,
        filename=file.filename,
        language=language,
        status="uploading",
        audio_path=str(file_path),
    )
    db.add(db_run)
    db.commit()

    # Initialize in-memory job state (for live progress)
    JOBS[run_id] = {
        "status": "uploading",
        "progress": "File uploaded successfully",
        "language": language,
        "transcript": None,
        "insights": None,
        "error": None,
        "file_path": str(file_path),
        "filename": file.filename,
    }

    # Start background processing
    background_tasks.add_task(run_pipeline, run_id, str(file_path), language, JOBS)

    return ProcessAudioResponse(run_id=run_id)


@app.get("/runs", response_model=List[RunListItem])
async def list_runs(db: Session = Depends(get_db)):
    """
    List all runs (for history)
    
    Returns lightweight metadata for all runs, newest first
    """
    runs = db.query(Run).order_by(Run.created_at.desc()).all()
    
    return [
        RunListItem(
            id=run.id,
            filename=run.filename,
            language=run.language,
            status=run.status,
            created_at=run.created_at,
        )
        for run in runs
    ]


@app.get("/runs/{run_id}", response_model=JobStatus)
async def get_run_status(run_id: str, db: Session = Depends(get_db)):
    """
    Get the status and results of a processing job.

    Checks in-memory JOBS first (for live progress), then database.
    Polls this endpoint to track progress.
    """
    # Check in-memory JOBS first for live progress
    if run_id in JOBS:
        job = JOBS[run_id]
        return JobStatus(
            status=job["status"],
            progress=job["progress"],
            transcript=job.get("transcript"),
            insights=job.get("insights"),
            error=job.get("error"),
            language=job.get("language"),
        )
    
    # Fall back to database for completed runs
    db_run = db.query(Run).filter(Run.id == run_id).first()
    if not db_run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Parse JSON fields
    transcript = None
    insights = None
    
    if db_run.transcript_json:
        try:
            transcript = json.loads(db_run.transcript_json)
        except json.JSONDecodeError:
            pass
    
    if db_run.insights_json:
        try:
            insights = json.loads(db_run.insights_json)
        except json.JSONDecodeError:
            pass
    
    return JobStatus(
        status=db_run.status,
        progress=f"Run {db_run.status}",
        transcript=transcript,
        insights=insights,
        error=db_run.error_message,
        language=db_run.language,
    )


@app.get("/runs/{run_id}/detail", response_model=RunDetail)
async def get_run_detail(run_id: str, db: Session = Depends(get_db)):
    """
    Get full run details including metadata
    
    Used when clicking a run from history
    """
    db_run = db.query(Run).filter(Run.id == run_id).first()
    if not db_run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Parse JSON fields
    transcript = None
    insights = None
    
    if db_run.transcript_json:
        try:
            transcript = json.loads(db_run.transcript_json)
        except json.JSONDecodeError:
            pass
    
    if db_run.insights_json:
        try:
            insights = json.loads(db_run.insights_json)
        except json.JSONDecodeError:
            pass
    
    return RunDetail(
        id=db_run.id,
        filename=db_run.filename,
        language=db_run.language,
        status=db_run.status,
        created_at=db_run.created_at,
        updated_at=db_run.updated_at,
        audio_path=db_run.audio_path,
        transcript=transcript,
        insights=insights,
        error=db_run.error_message,
    )


@app.get("/audio/{run_id}")
async def get_audio(run_id: str, db: Session = Depends(get_db)):
    """
    Serve audio file for a run
    
    Allows playing audio for historical runs
    """
    db_run = db.query(Run).filter(Run.id == run_id).first()
    if not db_run or not db_run.audio_path:
        raise HTTPException(status_code=404, detail="Audio not found")
    
    audio_path = Path(db_run.audio_path)
    if not audio_path.exists():
        raise HTTPException(
            status_code=404, 
            detail="Audio file not found on disk. It may have been deleted."
        )
    
    return FileResponse(audio_path)


@app.delete("/runs/{run_id}")
async def delete_run(run_id: str, db: Session = Depends(get_db)):
    """
    Delete a run and clean up associated files.
    """
    # Try to delete from database
    db_run = db.query(Run).filter(Run.id == run_id).first()
    if db_run:
        # Clean up audio file
        if db_run.audio_path:
            file_path = Path(db_run.audio_path)
            if file_path.exists():
                file_path.unlink()
        
        # Delete from database
        db.delete(db_run)
        db.commit()
    
    # Also remove from in-memory JOBS if present
    if run_id in JOBS:
        job = JOBS[run_id]
        # Clean up file
        if "file_path" in job:
            file_path = Path(job["file_path"])
            if file_path.exists():
                file_path.unlink()
        
        del JOBS[run_id]

    return {"message": "Run deleted successfully"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
