"""
Abstract Insight Provider Interface
"""

from abc import ABC, abstractmethod
from typing import Dict, List


class InsightProvider(ABC):
    """
    Abstract base class for insight analysis providers.

    All insight providers must implement the analyze method.
    """

    @abstractmethod
    def analyze(self, transcript: List[Dict], language: str = "en") -> Dict:
        """
        Analyze transcript and extract structured insights.

        Args:
            transcript: List of transcript segments with speaker labels
            language: Language code ('en' or 'es')

        Returns:
            Dictionary containing:
            {
                "summary": {
                    "bullets": [...],
                    "paragraph": "..."
                },
                "chapters": [
                    {
                        "title": "...",
                        "t_start": 0.0,
                        "t_end": 120.0
                    },
                    ...
                ],
                "technologies": [
                    {
                        "name": "...",
                        "timestamps": [45.0, 120.5],
                        "snippet": "..."
                    },
                    ...
                ],
                "key_moments": [
                    {
                        "label": "...",
                        "reason": "...",
                        "t_start": 45.0
                    },
                    ...
                ],
                "recruiter_signals": [
                    {
                        "signal": "...",
                        "quote": "...",
                        "t_start": 67.5
                    },
                    ...
                ]
            }
        """
        pass
