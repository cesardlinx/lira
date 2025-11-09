"""
Deepgram ASR Provider Implementation
"""

from pathlib import Path
from typing import Dict, List

from deepgram import DeepgramClient, FileSource, PrerecordedOptions

from .provider import AsrProvider


class DeepgramAsrProvider(AsrProvider):
    """
    Deepgram implementation of ASR provider.

    Uses Deepgram's Nova-2 model with diarization for speaker identification.
    """

    def __init__(self, api_key: str, timeout: float = 600.0):
        """
        Initialize Deepgram provider.

        Args:
            api_key: Deepgram API key
            timeout: Request timeout in seconds (default: 600s = 10 minutes)
        """
        self.api_key = api_key
        self.timeout = timeout
        # Configure client with extended timeout
        from deepgram import DeepgramClientOptions

        config = DeepgramClientOptions(options={"timeout": timeout})
        self.client = DeepgramClient(api_key, config)

    def transcribe(self, audio_path: str, language: str = "en") -> List[Dict]:
        """
        Transcribe audio using Deepgram with speaker diarization.

        Args:
            audio_path: Path to audio file
            language: Language code ('en' for English, 'es' for Spanish)

        Returns:
            List of transcript segments with speaker labels
        """
        # Read audio file
        audio_file_path = Path(audio_path)
        if not audio_file_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        with open(audio_file_path, "rb") as audio_file:
            buffer_data = audio_file.read()

        payload: FileSource = {
            "buffer": buffer_data,
        }

        # Map language code to Deepgram language parameter
        # Always use nova-3 model with explicit language parameter
        dg_language = "es" if language == "es" else "en"

        # Configure Deepgram options with nova-3 and language parameter
        options = PrerecordedOptions(
            model="nova-3",
            language=dg_language,
            smart_format=True,
            diarize=True,
            punctuate=True,
            paragraphs=False,
            utterances=True,  # Get speaker-separated segments
            detect_language=False,  # We let the user choose, don't auto-detect
        )

        # Make API call with extended timeout
        try:
            # Note: timeout is configured in the client initialization
            response = self.client.listen.prerecorded.v("1").transcribe_file(
                payload, options, timeout=self.timeout
            )

            # Parse response into our standard format
            transcript = self._parse_response(response)

            return transcript

        except TimeoutError as e:
            raise RuntimeError(
                f"Deepgram transcription timed out after {self.timeout}s. Try a shorter audio file or increase timeout."
            )
        except Exception as e:
            raise RuntimeError(f"Deepgram transcription failed: {str(e)}")

    def _parse_response(self, response) -> List[Dict]:
        """
        Parse Deepgram response into standard transcript format.

        Args:
            response: Deepgram API response

        Returns:
            List of transcript segments
        """
        transcript = []

        # Extract utterances (speaker-separated segments)
        if hasattr(response, "results") and response.results:
            results = response.results

            # Check if utterances are available
            if hasattr(results, "utterances") and results.utterances:
                for utterance in results.utterances:
                    segment = {
                        "speaker": f"S{utterance.speaker}",
                        "t_start": utterance.start,
                        "t_end": utterance.end,
                        "text": utterance.transcript,
                    }
                    transcript.append(segment)
            else:
                # Fallback: use channels/alternatives if no utterances
                # This happens if diarization fails
                if hasattr(results, "channels") and results.channels:
                    channel = results.channels[0]
                    if hasattr(channel, "alternatives") and channel.alternatives:
                        alt = channel.alternatives[0]

                        # Try to get words with timestamps
                        if hasattr(alt, "words") and alt.words:
                            # Group words into segments (every 10 seconds or so)
                            current_segment = {
                                "speaker": "S0",
                                "t_start": 0.0,
                                "t_end": 0.0,
                                "text": "",
                            }

                            for word in alt.words:
                                if (
                                    word.start - current_segment["t_start"] > 10.0
                                    and current_segment["text"]
                                ):
                                    # Save current segment
                                    transcript.append(current_segment)
                                    # Start new segment
                                    current_segment = {
                                        "speaker": "S0",
                                        "t_start": word.start,
                                        "t_end": word.end,
                                        "text": word.punctuated_word or word.word,
                                    }
                                else:
                                    # Add to current segment
                                    if not current_segment["text"]:
                                        current_segment["t_start"] = word.start
                                    current_segment["t_end"] = word.end
                                    current_segment["text"] += " " + (
                                        word.punctuated_word or word.word
                                    )

                            # Add final segment
                            if current_segment["text"]:
                                transcript.append(current_segment)
                        else:
                            # Last resort: just use the transcript text
                            transcript.append(
                                {
                                    "speaker": "S0",
                                    "t_start": 0.0,
                                    "t_end": 0.0,
                                    "text": alt.transcript,
                                }
                            )

        return transcript
