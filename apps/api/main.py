"""
LIRA API - FastAPI Backend
Main application entry point
"""

import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pipeline import run_pipeline
from pydantic import BaseModel

# Load environment variables from .env file
load_dotenv()


# In-memory job storage
JOBS: Dict[str, Dict] = {}

# Upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    print("🚀 LIRA API starting up...")
    print(f"📁 Upload directory: {UPLOAD_DIR.absolute()}")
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


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "LIRA API is running", "version": "1.0.0", "status": "healthy"}


@app.post("/process-audio", response_model=ProcessAudioResponse)
async def process_audio(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    language: str = Form("en"),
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

    # Initialize job state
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


@app.get("/runs/{run_id}", response_model=JobStatus)
async def get_run_status(run_id: str):
    """
    Get the status and results of a processing job.

    Polls this endpoint to track progress.
    """
    if run_id not in JOBS:
        raise HTTPException(status_code=404, detail="Run not found")

    job = JOBS[run_id]

    return JobStatus(
        status=job["status"],
        progress=job["progress"],
        transcript=job.get("transcript"),
        insights=job.get("insights"),
        error=job.get("error"),
    )


@app.delete("/runs/{run_id}")
async def delete_run(run_id: str):
    """
    Delete a run and clean up associated files.
    """
    if run_id not in JOBS:
        raise HTTPException(status_code=404, detail="Run not found")

    job = JOBS[run_id]

    # Clean up file
    if "file_path" in job:
        file_path = Path(job["file_path"])
        if file_path.exists():
            file_path.unlink()

    # Remove from jobs
    del JOBS[run_id]

    return {"message": "Run deleted successfully"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
