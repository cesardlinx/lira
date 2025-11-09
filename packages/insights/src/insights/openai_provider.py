"""
OpenAI GPT Insight Provider Implementation
"""

import json
from typing import Dict, List

from openai import OpenAI

from .provider import InsightProvider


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

    def analyze(self, transcript: List[Dict], language: str = "en") -> Dict:
        """
        Analyze transcript using OpenAI GPT.

        Args:
            transcript: List of transcript segments
            language: Language code ('en' or 'es')

        Returns:
            Dictionary of structured insights
        """
        # Format transcript for LLM
        formatted_transcript = self._format_transcript(transcript)

        # Create prompt
        prompt = self._build_prompt(formatted_transcript, language)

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

            return insights

        except Exception as e:
            raise RuntimeError(f"OpenAI analysis failed: {str(e)}")

    def _format_transcript(self, transcript: List[Dict]) -> str:
        """
        Format transcript segments into readable text.

        Args:
            transcript: List of transcript segments

        Returns:
            Formatted transcript string
        """
        lines = []
        for segment in transcript:
            timestamp = self._format_timestamp(segment["t_start"])
            lines.append(f"[{timestamp}] {segment['speaker']}: {segment['text']}")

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

    def _build_prompt(self, formatted_transcript: str, language: str = "en") -> str:
        """
        Build the analysis prompt.

        Args:
            formatted_transcript: Formatted transcript text
            language: Language code ('en' or 'es')

        Returns:
            Complete prompt string
        """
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

        return f"""Analyze this technical interview transcript and extract structured insights.

{lang_instruction}

CRITICAL INSTRUCTIONS:
- Return output in the same language as the transcript (English or Spanish).
- Only include questions that are clearly asked by the interviewer.
- Use the timestamp (t_start) of the utterance where the question begins.
- Do not invent or guess—if unsure, omit.
- Return strictly valid JSON matching the provided schema.

TRANSCRIPT:
{formatted_transcript}

Provide a JSON response with the following structure:

{{
  "summary": {{
    "bullets": ["key point 1", "key point 2", "key point 3"],
    "paragraph": "A comprehensive paragraph summarizing the interview..."
  }},
  "chapters": [
    {{
      "title": "Introduction",
      "t_start": 0.0,
      "t_end": 120.0
    }}
  ],
  "technologies": [
    {{
      "name": "Python",
      "timestamps": [45.0, 120.5],
      "snippet": "Brief quote mentioning the technology"
    }}
  ],
  "key_moments": [
    {{
      "label": "Strong problem-solving demonstration",
      "reason": "Candidate explained a complex algorithm clearly",
      "t_start": 180.5
    }}
  ],
  "recruiter_signals": [
    {{
      "signal": "positive|negative|neutral",
      "quote": "Direct quote from transcript",
      "t_start": 67.5
    }}
  ],
  "questions": [
    {{
      "question": "What is your experience with Python?",
      "t_start": 45.0
    }}
  ]
}}

Guidelines:
- Extract 3-5 summary bullets highlighting key takeaways
- Identify major conversation chapters/topics
- List all technologies/tools/frameworks mentioned
- Flag key moments that demonstrate candidate strengths or concerns
- Identify recruiter signals (communication style, enthusiasm, red flags, green flags)
- Use actual timestamps from the transcript
- Keep quotes concise but meaningful
{lang_note}
QUESTIONS ASKED:
- Identify the interviewer and extract their questions verbatim or very lightly cleaned (preserve meaning).
- Each entry: {{"question": <string>, "t_start": <number>}}.
- Only include questions with explicit interrogative intent (e.g., ends with ?, starts with question words, or clear rising intonation markers in the transcript).
- If interviewer cannot be confidently determined, infer via heuristics: the speaker who asks in early turns and asks most question-like utterances.
- Do not include the candidate's clarifying questions.
- Max 50 questions.
- Questions must be in the SAME LANGUAGE as the transcript.

- Return ONLY valid JSON, no markdown or additional text
"""
