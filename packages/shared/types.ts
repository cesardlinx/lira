/**
 * LIRA Shared TypeScript Types
 * 
 * These types mirror the Python Pydantic models for frontend use.
 */

export type JobStatus = 
  | "uploading"
  | "transcribing"
  | "analyzing"
  | "complete"
  | "error";

export interface TranscriptSegment {
  speaker: string;
  t_start: number;
  t_end: number;
  text: string;
}

export interface Summary {
  bullets: string[];
  paragraph: string;
}

export interface Chapter {
  title: string;
  t_start: number;
  t_end: number;
}

export interface Technology {
  name: string;
  timestamps: number[];
  snippet: string;
}

export interface KeyMoment {
  label: string;
  reason: string;
  t_start: number;
}

export interface RecruiterSignal {
  signal: "positive" | "negative" | "neutral";
  quote: string;
  t_start: number;
}

export interface Insights {
  summary: Summary;
  chapters: Chapter[];
  technologies: Technology[];
  key_moments: KeyMoment[];
  recruiter_signals: RecruiterSignal[];
}

export interface JobState {
  status: JobStatus;
  progress: string;
  transcript?: TranscriptSegment[];
  insights?: Insights;
  error?: string;
}

export interface ProcessAudioResponse {
  run_id: string;
}

