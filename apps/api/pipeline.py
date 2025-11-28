"""
LIRA Processing Pipeline
Orchestrates ASR transcription and insights analysis
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add packages to path
packages_path = Path(__file__).parent.parent.parent / "packages"
sys.path.insert(0, str(packages_path / "asr" / "src"))
sys.path.insert(0, str(packages_path / "insights" / "src"))
sys.path.insert(0, str(packages_path / "shared" / "src"))

from asr.deepgram_provider import DeepgramAsrProvider  # noqa: E402

# Import database utilities
from db import Run, SessionLocal  # noqa: E402
from insights.openai_provider import OpenAIInsightProvider  # noqa: E402


def run_pipeline(run_id: str, audio_path: str, language: str, jobs: Dict[str, Dict]):
    """
    Background task that runs the complete processing pipeline.

    Steps:
    1. Transcribe audio using Deepgram
    2. Analyze transcript using OpenAI
    3. Update job state at each step

    Args:
        run_id: Unique identifier for this job
        audio_path: Path to the uploaded audio file
        language: Language code ('en' or 'es')
        jobs: Reference to the global JOBS dictionary
    """
    try:
        # Update status: Starting transcription
        jobs[run_id]["status"] = "transcribing"
        jobs[run_id]["progress"] = "Transcribing audio..."

        # Step 1: Transcribe with Deepgram
        deepgram_api_key = os.getenv("DEEPGRAM_API_KEY")
        if not deepgram_api_key:
            raise ValueError("DEEPGRAM_API_KEY environment variable not set")

        asr_provider = DeepgramAsrProvider(api_key=deepgram_api_key)
        transcript = asr_provider.transcribe(audio_path, language=language)

        # Store transcript
        jobs[run_id]["transcript"] = transcript

        # Update status: Starting analysis
        jobs[run_id]["status"] = "analyzing"
        jobs[run_id]["progress"] = "Analyzing transcript..."

        # Step 2: Analyze with OpenAI
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        insights_provider = OpenAIInsightProvider(api_key=openai_api_key)
        insights = insights_provider.analyze(transcript, language=language)

        # Store insights
        jobs[run_id]["insights"] = insights

        # Update status: Complete
        jobs[run_id]["status"] = "complete"
        jobs[run_id]["progress"] = "Processing complete!"

        # Persist to database
        db = SessionLocal()
        try:
            db_run = db.query(Run).filter(Run.id == run_id).first()
            if db_run:
                db_run.status = "complete"
                db_run.transcript_json = json.dumps(transcript)
                db_run.insights_json = json.dumps(insights)
                db_run.updated_at = datetime.utcnow()
                db.commit()
        except Exception as db_error:
            print(f"Failed to save to database: {str(db_error)}")
        finally:
            db.close()

    except Exception as e:
        # Handle errors
        jobs[run_id]["status"] = "error"
        jobs[run_id]["error"] = str(e)
        jobs[run_id]["progress"] = f"Error: {str(e)}"
        print(f"Error in pipeline for run {run_id}: {str(e)}")

        # Persist error to database
        db = SessionLocal()
        try:
            db_run = db.query(Run).filter(Run.id == run_id).first()
            if db_run:
                db_run.status = "error"
                db_run.error_message = str(e)
                db_run.updated_at = datetime.utcnow()
                db.commit()
        except Exception as db_error:
            print(f"Failed to save error to database: {str(db_error)}")
        finally:
            db.close()
