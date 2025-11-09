# LIRA Insights Package

Insight analysis provider wrapper with abstract interface and OpenAI GPT implementation.

## Features

- Abstract `InsightProvider` interface for implementing multiple analysis backends
- OpenAI GPT-4 implementation
- Structured output with summaries, chapters, technologies, key moments, and recruiter signals

## Usage

```python
from insights import OpenAIInsightProvider

# Initialize provider
provider = OpenAIInsightProvider(api_key="your_openai_api_key")

# Analyze transcript
transcript = [
    {"speaker": "S1", "t_start": 0.0, "t_end": 5.0, "text": "..."},
    ...
]

insights = provider.analyze(transcript)

# Output structure:
# {
#     "summary": {
#         "bullets": [...],
#         "paragraph": "..."
#     },
#     "chapters": [...],
#     "technologies": [...],
#     "key_moments": [...],
#     "recruiter_signals": [...]
# }
```

## Installation

For development:
```bash
pip install -e .
```

## Implementing Custom Providers

Extend the `InsightProvider` abstract class:

```python
from insights import InsightProvider

class CustomInsightProvider(InsightProvider):
    def analyze(self, transcript: List[Dict]) -> Dict:
        # Your implementation here
        pass
```

