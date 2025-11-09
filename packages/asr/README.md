# LIRA ASR Package

ASR (Automatic Speech Recognition) provider wrapper with abstract interface and Deepgram implementation.

## Features

- Abstract `AsrProvider` interface for implementing multiple ASR backends
- Deepgram implementation with speaker diarization
- Standardized output format

## Usage

```python
from asr import DeepgramAsrProvider

# Initialize provider
provider = DeepgramAsrProvider(api_key="your_deepgram_api_key")

# Transcribe audio
transcript = provider.transcribe("path/to/audio.mp3")

# Output format:
# [
#     {
#         "speaker": "S1",
#         "t_start": 0.0,
#         "t_end": 3.5,
#         "text": "Hello, welcome to the interview..."
#     },
#     ...
# ]
```

## Installation

For development:
```bash
pip install -e .
```

## Implementing Custom Providers

Extend the `AsrProvider` abstract class:

```python
from asr import AsrProvider

class CustomAsrProvider(AsrProvider):
    def transcribe(self, audio_path: str) -> List[Dict]:
        # Your implementation here
        pass
```

