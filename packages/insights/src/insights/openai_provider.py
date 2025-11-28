"""
OpenAI GPT Insight Provider Implementation
"""

import json
import re
from typing import Any, Dict, List

from openai import OpenAI

from .provider import InsightProvider
from .tech_alignment import align_technologies_with_transcript
from .time_alignment import snap_insights_to_transcript


def normalize_timestamp(value: Any) -> float:
    """
    Normalize timestamp to numeric seconds.

    Handles multiple input formats:
    - Numeric values (int/float): returned as float
    - "hh:mm:ss" string: converted to seconds
    - "mm:ss" string: converted to seconds
    - "ss" string: converted to float
    - Empty/invalid: returns 0.0

    Args:
        value: Timestamp value (number or string)

    Returns:
        Timestamp in seconds as float

    Examples:
        >>> normalize_timestamp(970.5)
        970.5
        >>> normalize_timestamp("16:10")
        970.0
        >>> normalize_timestamp("01:02:03")
        3723.0
        >>> normalize_timestamp("45")
        45.0
        >>> normalize_timestamp("")
        0.0
    """
    # If already a number, return as float
    if isinstance(value, (int, float)):
        return float(value)

    # If not a string, default to 0.0
    if not isinstance(value, str):
        return 0.0

    # Strip whitespace
    value = value.strip()

    # Empty string
    if not value:
        return 0.0

    # Try to parse as time format (hh:mm:ss, mm:ss, or ss)
    time_pattern = (
        r"^(\d+):(\d+):(\d+(?:\.\d+)?)$|^(\d+):(\d+(?:\.\d+)?)$|^(\d+(?:\.\d+)?)$"
    )
    match = re.match(time_pattern, value)

    if match:
        groups = match.groups()

        # hh:mm:ss format
        if groups[0] is not None:
            hours = int(groups[0])
            minutes = int(groups[1])
            seconds = float(groups[2])
            return hours * 3600 + minutes * 60 + seconds

        # mm:ss format
        elif groups[3] is not None:
            minutes = int(groups[3])
            seconds = float(groups[4])
            return minutes * 60 + seconds

        # ss format
        elif groups[5] is not None:
            return float(groups[5])

    # Try to parse as plain number
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


class OpenAIInsightProvider(InsightProvider):
    """
    OpenAI GPT implementation of insight provider.

    Uses GPT-4 to analyze interview transcripts and extract structured insights.
    """

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        """
        Initialize OpenAI provider.

        Args:
            api_key: OpenAI API key
            model: Model to use (default: gpt-4o-mini)
                   Options: gpt-4o-mini (fastest/cheapest), gpt-4o (most capable), gpt-4-turbo
        """
        self.api_key = api_key
        self.model = model
        self.client = OpenAI(api_key=api_key)

    def analyze(
        self, transcript: List[Dict], language: str = "en", audio_duration: float = None
    ) -> Dict:
        """
        Analyze transcript using OpenAI GPT.

        Args:
            transcript: List of transcript segments
            language: Language code ('en' or 'es')
            audio_duration: Audio duration in seconds (optional, for dynamic chapter count)

        Returns:
            Dictionary of structured insights
        """
        # Format transcript for LLM
        formatted_transcript = self._format_transcript(transcript)

        # Calculate dynamic chapter count based on duration
        min_chapters, max_chapters = self._calculate_chapter_range(audio_duration)

        # Create prompt
        prompt = self._build_prompt(
            formatted_transcript, language, audio_duration, min_chapters, max_chapters
        )

        # Call OpenAI API
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert recruiter analyzing technical interview transcripts. "
                        "You extract structured insights to help recruiters make informed decisions. "
                        "Always respond with valid JSON only, no markdown or additional text.",
                    },
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},  # Ensure JSON response
                temperature=0.7,
                max_tokens=4000,
            )

            # Parse response
            content = response.choices[0].message.content
            insights = json.loads(content)

            # Normalize all timestamps to ensure they are numeric seconds
            insights = self._normalize_insight_timestamps(insights)

            # Snap key_moments and recruiter_signals to transcript anchors
            insights = snap_insights_to_transcript(
                insights,
                transcript,
                sections=["key_moments", "recruiter_signals"],
                tolerance=2.0,
                max_distance=30.0,
            )

            # Align technologies with actual transcript occurrences
            insights = align_technologies_with_transcript(
                insights,
                transcript,
                max_time_drift=30.0,
                drop_hallucinations=True,
            )

            return insights

        except Exception as e:
            raise RuntimeError(f"OpenAI analysis failed: {str(e)}")

    def _format_transcript(self, transcript: List[Dict]) -> str:
        """
        Format transcript segments into readable text.

        Includes both absolute seconds and MM:SS format to help LLM
        extract correct timestamps.

        Args:
            transcript: List of transcript segments

        Returns:
            Formatted transcript string
        """
        lines = []
        for segment in transcript:
            # Include BOTH absolute seconds and formatted time
            seconds = segment["t_start"]
            formatted = self._format_timestamp(seconds)
            # Format: [440.5s @ 07:20] Speaker A: text
            lines.append(
                f"[{seconds:.1f}s @ {formatted}] {segment['speaker']}: {segment['text']}"
            )

        return "\n".join(lines)

    def _format_timestamp(self, seconds: float) -> str:
        """
        Format seconds as MM:SS.

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp string
        """
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

    def _calculate_chapter_range(self, audio_duration: float = None) -> tuple:
        """
        Calculate dynamic chapter count range based on audio duration.

        Rules:
        - < 10 minutes:  3-4 chapters
        - 10-30 minutes: 5-6 chapters
        - 30-60 minutes: 6-8 chapters
        - > 60 minutes:  8-10 chapters

        Args:
            audio_duration: Audio duration in seconds (None = use defaults)

        Returns:
            Tuple of (min_chapters, max_chapters)
        """
        if audio_duration is None:
            # Default if duration not available
            return (4, 6)

        duration_minutes = audio_duration / 60

        if duration_minutes < 10:
            return (3, 4)
        elif duration_minutes < 30:
            return (5, 6)
        elif duration_minutes < 60:
            return (6, 8)
        else:  # >= 60 minutes
            return (8, 10)

    def _normalize_insight_timestamps(self, insights: Dict) -> Dict:
        """
        Normalize all timestamp fields in insights to numeric seconds.

        Defensive parsing to handle cases where LLM returns timestamps as strings.
        Applies normalize_timestamp() to all t_start, t_end, and timestamps fields.

        Args:
            insights: Raw insights dictionary from LLM

        Returns:
            Insights with all timestamps normalized to float seconds
        """
        # Normalize questions
        if "questions" in insights and isinstance(insights["questions"], list):
            for question in insights["questions"]:
                if "t_start" in question:
                    question["t_start"] = normalize_timestamp(question["t_start"])

        # Normalize chapters
        if "chapters" in insights and isinstance(insights["chapters"], list):
            for chapter in insights["chapters"]:
                if "t_start" in chapter:
                    chapter["t_start"] = normalize_timestamp(chapter["t_start"])
                if "t_end" in chapter:
                    chapter["t_end"] = normalize_timestamp(chapter["t_end"])

        # Normalize technologies
        if "technologies" in insights and isinstance(insights["technologies"], list):
            for tech in insights["technologies"]:
                if "timestamps" in tech and isinstance(tech["timestamps"], list):
                    tech["timestamps"] = [
                        normalize_timestamp(ts) for ts in tech["timestamps"]
                    ]

        # Normalize key_moments
        if "key_moments" in insights and isinstance(insights["key_moments"], list):
            for moment in insights["key_moments"]:
                if "t_start" in moment:
                    moment["t_start"] = normalize_timestamp(moment["t_start"])

        # Normalize recruiter_signals
        if "recruiter_signals" in insights and isinstance(
            insights["recruiter_signals"], list
        ):
            for signal in insights["recruiter_signals"]:
                if "t_start" in signal:
                    signal["t_start"] = normalize_timestamp(signal["t_start"])

        return insights

    def _build_prompt(
        self,
        formatted_transcript: str,
        language: str = "en",
        audio_duration: float = None,
        min_chapters: int = 4,
        max_chapters: int = 6,
    ) -> str:
        """
        Build the analysis prompt.

        Args:
            formatted_transcript: Formatted transcript text
            language: Language code ('en' or 'es')
            audio_duration: Audio duration in seconds
            min_chapters: Minimum number of chapters to generate
            max_chapters: Maximum number of chapters to generate

        Returns:
            Complete prompt string
        """
        # Calculate duration in minutes for display
        duration_minutes = audio_duration / 60 if audio_duration else None
        duration_str = (
            f"{duration_minutes:.1f} minutes ({audio_duration:.0f} seconds)"
            if duration_minutes
            else "unknown duration"
        )
        # Language-specific instructions
        if language == "es":
            lang_instruction = """IMPORTANTE: Esta es una entrevista en ESPAÑOL. 
Debes responder COMPLETAMENTE en ESPAÑOL. 
Todos los campos de texto (summary, chapters, technologies, key_moments, recruiter_signals, questions) 
deben estar escritos en español. Los títulos de sección, descripciones, preguntas, y todo el contenido 
textual debe ser en español."""
            lang_note = "- RESPOND IN SPANISH (Español)\n- All section titles and content must be in Spanish\n"
        else:
            lang_instruction = """IMPORTANT: This is an interview in ENGLISH. 
You must respond COMPLETELY in ENGLISH. 
All text fields (summary, chapters, technologies, key_moments, recruiter_signals, questions) 
must be written in English. Section titles, descriptions, questions, and all textual content 
must be in English."""
            lang_note = "- RESPOND IN ENGLISH\n- All section titles and content must be in English\n"

        # Chapter generation instructions
        chapter_instruction = f"""
CHAPTER GENERATION RULES (AUDIO DURATION: {duration_str}):
- Generate between {min_chapters} and {max_chapters} chapters (MINIMUM {min_chapters} REQUIRED)
- Segment the interview naturally based on topic flow and speaker transitions
- DO NOT invent artificial transitions just to fill chapter count
- If the interview has long continuous sections, create fewer but more meaningful chapters
- Each chapter should represent a distinct phase or topic in the conversation
- Chapters must cover the full interview duration without gaps
- Use natural topic boundaries (question transitions, subject changes, etc.)
"""

        return f"""Analyze this technical interview transcript and extract structured insights.

{lang_instruction}

{chapter_instruction}

CRITICAL INSTRUCTIONS FOR TIMESTAMPS:
- The transcript shows timestamps in format: [XXXs @ MM:SS]
  - The XXXs part is ABSOLUTE SECONDS from audio start (e.g., 440.5s)
  - The @ MM:SS part is just for human readability
- **YOU MUST USE THE ABSOLUTE SECONDS VALUE (XXXs) FOR ALL TIMESTAMPS**
- ALL timestamps in your response MUST be NUMERIC SECONDS (float), NOT STRINGS
  - t_start, t_end, timestamps fields = NUMBERS in SECONDS from audio start
  - Example: If transcript shows [440.5s @ 07:20], use 440.5 (or 440.0)
  - Example: If transcript shows [970.0s @ 16:10], use 970.0
  - DO NOT use the MM:SS format, DO NOT extract just seconds portion
- For questions: use the t_start from the transcript line where question appears
- For technologies: use the t_start from lines where technology is mentioned
- For key moments: use the t_start from the relevant transcript line
- For recruiter signals: use the t_start from the line with the quote
- Only include questions clearly asked by the interviewer.
- Do not invent or guess—if unsure, omit.
- Return strictly valid JSON matching the provided schema.
- Respond in the same language as the transcript content.

TRANSCRIPT FORMAT EXAMPLE:
[0.0s @ 00:00] Speaker A: Hello
[440.5s @ 07:20] Speaker B: What is your experience?
                  ^^^^^^ USE THIS ABSOLUTE SECONDS VALUE

ACTUAL TRANSCRIPT:
{formatted_transcript}

Provide a JSON response with the following structure (timestamps are absolute seconds):

{{
  "ai_scorecard": {{
    "communication_clarity": {{
      "score": 0,
      "explanation": ""
    }},
    "technical_depth": {{
      "score": 0,
      "explanation": ""
    }},
    "confidence_level": {{
      "score": 0,
      "explanation": ""
    }},
    "seniority_indicator": {{
      "score": 0,
      "explanation": ""
    }},
    "cultural_alignment": {{
      "score": 0,
      "explanation": ""
    }},
    "soft_skills": {{
      "score": 0,
      "explanation": ""
    }}
  }},
  "summary": {{
    "bullets": ["key point 1", "key point 2", "key point 3"],
    "paragraph": "A comprehensive paragraph summarizing the interview..."
  }},
  "chapters": [
    {{
      "title": "Introduction",
      "t_start": 0.0,
      "t_end": 120.5
    }},
    {{
      "title": "Technical Discussion",
      "t_start": 120.5,
      "t_end": 680.0
    }}
  ],
  "technologies": [
    {{
      "name": "Python",
      "timestamps": [440.5, 523.0, 891.5],
      "snippet": "Brief quote mentioning the technology"
    }}
  ],
  "key_moments": [
    {{
      "label": "Strong problem-solving demonstration",
      "reason": "Candidate explained a complex algorithm clearly",
      "t_start": 780.5
    }}
  ],
  "recruiter_signals": [
    {{
      "signal": "positive|negative|neutral",
      "quote": "Direct quote from transcript",
      "t_start": 567.0
    }}
  ],
  "questions": [
    {{
      "question": "What is your experience with Python?",
      "t_start": 440.5
    }},
    {{
      "question": "Can you describe a challenging project?",
      "t_start": 680.0
    }}
  ]
}}

AI SCORECARD INSTRUCTIONS:
Analyze the candidate's performance along several dimensions and assign each a score from 0 to 100 with a short explanation (1-2 sentences).

Dimensions to evaluate:
1. **communication_clarity**: How clearly does the candidate express ideas? Are explanations well-structured and easy to follow?
2. **technical_depth**: How deep is the candidate's technical knowledge? Do they demonstrate strong understanding of concepts?
3. **confidence_level**: How confident does the candidate appear? Are they assertive without being arrogant?
4. **seniority_indicator**: Based on experience discussed, what level does the candidate appear to be? (Junior ~30-50, Mid ~50-70, Senior ~70-85, Staff+ ~85-100)
5. **cultural_alignment**: Based on communication style, values discussed, and approach to problems, how well might they fit a collaborative tech culture?
6. **soft_skills**: Problem-solving approach, collaboration mentions, adaptability, learning attitude, etc.

Scoring guidelines:
- Scores MUST be integers between 0 and 100
- Base assessment ONLY on transcript content - do not guess beyond what is discussed
- If insufficient information for a dimension, provide a conservative score (around 50) and mention the limitation in the explanation
- Be realistic - not all candidates score 90+ on everything
- Scores should reflect actual evidence from the interview

REMEMBER: All timestamp values MUST be absolute seconds from audio start (the XXXs values from transcript).

Guidelines:
- Extract 3-5 summary bullets highlighting key takeaways
- **CHAPTERS**: Create {min_chapters} to {max_chapters} meaningful chapters based on natural conversation flow
  - Minimum {min_chapters} chapters REQUIRED
  - Identify major topic transitions, question phases, or subject changes
  - Ensure chapters cover the full interview without gaps
  - Use absolute time ranges (t_start and t_end in seconds)
- List all technologies/tools/frameworks mentioned with absolute timestamps
- Flag key moments that demonstrate candidate strengths or concerns
- Identify recruiter signals (communication style, enthusiasm, red flags)
- **EXTRACT TIMESTAMPS FROM THE [XXXs @ MM:SS] FORMAT**:
  - Read the XXXs value (absolute seconds from audio start)
  - Return that exact numeric value in your JSON
  - Example: [440.5s @ 07:20] → use t_start: 440.5
  - Example: [970.0s @ 16:10] → use t_start: 970.0
- Keep quotes concise but meaningful
{lang_note}
QUESTIONS ASKED:
- Identify the interviewer and extract questions verbatim or lightly cleaned
- For EACH question, find its transcript line and extract the XXXs value
- Each entry: {{"question": <string>, "t_start": <number in seconds>}}
- Only include questions with explicit interrogative intent
- If interviewer cannot be determined, infer via heuristics
- Do not include the candidate's clarifying questions
- Max 50 questions
- Questions must be in the SAME LANGUAGE as the transcript

TECHNOLOGIES MENTIONED:
- For each technology, record ALL transcript lines where it's mentioned
- Extract the XXXs value from each [XXXs @ MM:SS] marker
- "timestamps" array contains absolute seconds where tech is discussed

KEY MOMENTS & RECRUITER SIGNALS:
- Extract the XXXs value from the transcript line of the moment/signal
- Use that absolute seconds value for t_start

- Return ONLY valid JSON, no markdown or additional text
"""
