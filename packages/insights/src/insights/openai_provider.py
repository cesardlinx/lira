"""
OpenAI GPT Insight Provider Implementation
"""
import json
from typing import List, Dict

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
    
    def analyze(self, transcript: List[Dict]) -> Dict:
        """
        Analyze transcript using OpenAI GPT.
        
        Args:
            transcript: List of transcript segments
            
        Returns:
            Dictionary of structured insights
        """
        # Format transcript for LLM
        formatted_transcript = self._format_transcript(transcript)
        
        # Create prompt
        prompt = self._build_prompt(formatted_transcript)
        
        # Call OpenAI API
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert recruiter analyzing technical interview transcripts. "
                                   "You extract structured insights to help recruiters make informed decisions. "
                                   "Always respond with valid JSON only, no markdown or additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},  # Ensure JSON response
                temperature=0.7,
                max_tokens=4000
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
    
    def _build_prompt(self, formatted_transcript: str) -> str:
        """
        Build the analysis prompt.
        
        Args:
            formatted_transcript: Formatted transcript text
            
        Returns:
            Complete prompt string
        """
        return f"""Analyze this technical interview transcript and extract structured insights.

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
- Return ONLY valid JSON, no markdown or additional text
"""

