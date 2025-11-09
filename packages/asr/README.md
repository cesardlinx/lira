# LIRA ASR Package

ASR (Automatic Speech Recognition) provider wrapper with abstract interface and Deepgram implementation.

## Features

- Abstract `AsrProvider` interface for implementing multiple ASR backends
- Deepgram implementation with speaker diarization
- Multi-language support (English and Spanish)
- Standardized output format

## Usage

```python
from asr import DeepgramAsrProvider

# Initialize provider
provider = DeepgramAsrProvider(api_key="your_deepgram_api_key")

# Transcribe audio in English (default)
transcript = provider.transcribe("path/to/audio.mp3")

# Transcribe audio in Spanish
transcript = provider.transcribe("path/to/audio.mp3", language="es")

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

## Language Support

The provider supports the following languages:
- `"en"` - English (default)
- `"es"` - Spanish (Español)

### Deepgram Configuration

The provider uses:
- **Model**: `nova-3` (latest Nova model)
- **Language parameter**: Explicitly set based on user selection
- **Features**:
  - Speaker diarization (`diarize=True`)
  - Utterances with timestamps (`utterances=True`)
  - Smart formatting (`smart_format=True`)
  - Punctuation (`punctuate=True`)
  - No automatic language detection (`detect_language=False`)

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
    def transcribe(self, audio_path: str, language: str = "en") -> List[Dict]:
        # Your implementation here
        pass
```

## Testing

To verify the provider works correctly:

```python
import os
from asr import DeepgramAsrProvider

api_key = os.getenv("DEEPGRAM_API_KEY")
provider = DeepgramAsrProvider(api_key=api_key)

# Test English
transcript_en = provider.transcribe("test_audio_en.mp3", language="en")
print(f"English transcript: {len(transcript_en)} segments")

# Test Spanish
transcript_es = provider.transcribe("test_audio_es.mp3", language="es")
print(f"Spanish transcript: {len(transcript_es)} segments")
```

## Notes

- The provider uses Nova-3 model with explicit language parameter for best accuracy
- Speaker labels are automatically assigned (S0, S1, S2, etc.)
- Timestamps are provided in seconds with millisecond precision
- The provider handles timeout configuration (default: 600 seconds)

