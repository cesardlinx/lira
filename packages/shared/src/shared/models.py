"""
Shared Pydantic Models
"""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    """Job processing status"""
    UPLOADING = "uploading"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    COMPLETE = "complete"
    ERROR = "error"


class TranscriptSegment(BaseModel):
    """A single segment of the transcript with speaker and timing"""
    speaker: str = Field(..., description="Speaker identifier (e.g., 'S1', 'S2')")
    t_start: float = Field(..., description="Start time in seconds")
    t_end: float = Field(..., description="End time in seconds")
    text: str = Field(..., description="Transcribed text")


class Summary(BaseModel):
    """Interview summary"""
    bullets: List[str] = Field(..., description="Key points as bullet points")
    paragraph: str = Field(..., description="Comprehensive paragraph summary")


class Chapter(BaseModel):
    """A chapter/section of the interview"""
    title: str = Field(..., description="Chapter title")
    t_start: float = Field(..., description="Start time in seconds")
    t_end: float = Field(..., description="End time in seconds")


class Technology(BaseModel):
    """A technology/tool/framework mentioned in the interview"""
    name: str = Field(..., description="Technology name")
    timestamps: List[float] = Field(..., description="Timestamps where mentioned")
    snippet: str = Field(..., description="Brief quote mentioning the technology")


class KeyMoment(BaseModel):
    """A notable moment in the interview"""
    label: str = Field(..., description="Brief label for the moment")
    reason: str = Field(..., description="Why this moment is significant")
    t_start: float = Field(..., description="Timestamp in seconds")


class RecruiterSignal(BaseModel):
    """A signal for recruiters (positive, negative, or neutral)"""
    signal: str = Field(..., description="Signal type: positive, negative, or neutral")
    quote: str = Field(..., description="Direct quote from transcript")
    t_start: float = Field(..., description="Timestamp in seconds")


class Insights(BaseModel):
    """Complete insights analysis"""
    summary: Summary
    chapters: List[Chapter]
    technologies: List[Technology]
    key_moments: List[KeyMoment]
    recruiter_signals: List[RecruiterSignal]


class JobState(BaseModel):
    """Complete job state"""
    status: JobStatus
    progress: str
    transcript: Optional[List[TranscriptSegment]] = None
    insights: Optional[Insights] = None
    error: Optional[str] = None

