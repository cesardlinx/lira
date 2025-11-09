"""
Abstract ASR Provider Interface
"""
from abc import ABC, abstractmethod
from typing import List, Dict


class AsrProvider(ABC):
    """
    Abstract base class for ASR (Automatic Speech Recognition) providers.
    
    All ASR providers must implement the transcribe method.
    """
    
    @abstractmethod
    def transcribe(self, audio_path: str) -> List[Dict]:
        """
        Transcribe audio file with speaker diarization.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of transcript segments with speaker labels:
            [
                {
                    "speaker": "S1",
                    "t_start": 0.0,
                    "t_end": 3.5,
                    "text": "Hello, welcome to the interview..."
                },
                ...
            ]
        """
        pass

