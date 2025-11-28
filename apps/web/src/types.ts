/**
 * TypeScript types for LIRA frontend
 * Copied from packages/shared/types.ts
 */

export type JobStatus = 
  | "uploading"
  | "transcribing"
  | "analyzing"
  | "complete"
  | "error";

export type Language = "en" | "es";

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

export interface Question {
  question: string;
  t_start: number;
}

export interface ScorecardDimension {
  score: number;
  explanation: string;
}

export interface AIScorecard {
  communication_clarity: ScorecardDimension;
  technical_depth: ScorecardDimension;
  confidence_level: ScorecardDimension;
  seniority_indicator: ScorecardDimension;
  cultural_alignment: ScorecardDimension;
  soft_skills: ScorecardDimension;
}

export interface Insights {
  ai_scorecard?: AIScorecard;
  summary: Summary;
  chapters: Chapter[];
  technologies: Technology[];
  key_moments: KeyMoment[];
  recruiter_signals: RecruiterSignal[];
  questions: Question[];
}

export interface JobState {
  status: JobStatus;
  progress: string;
  transcript?: TranscriptSegment[];
  insights?: Insights;
  error?: string;
  language?: Language;
}

export interface ProcessAudioResponse {
  run_id: string;
}

export interface RunListItem {
  id: string;
  filename: string;
  language: Language;
  status: JobStatus;
  created_at: string;
}

export interface RunDetail {
  id: string;
  filename: string;
  language: Language;
  status: JobStatus;
  created_at: string;
  updated_at: string;
  audio_path: string | null;
  transcript: TranscriptSegment[] | null;
  insights: Insights | null;
  error: string | null;
}

