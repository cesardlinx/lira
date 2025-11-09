# Contributing to LIRA

Thank you for your interest in contributing to LIRA!

## Development Setup

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Deepgram API key
- OpenAI API key

### Setting Up the Backend

```bash
cd apps/api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the server
uvicorn main:app --reload
```

### Setting Up the Frontend

```bash
cd apps/web
npm install
npm run dev
```

### Installing Packages

To work on the packages in development mode:

```bash
# ASR package
cd packages/asr
pip install -e .

# Insights package
cd packages/insights
pip install -e .

# Shared package
cd packages/shared
pip install -e .
```

## Project Structure

```
lira/
├── apps/
│   ├── api/          # FastAPI backend
│   └── web/          # React frontend
├── packages/
│   ├── asr/          # ASR provider interface & implementations
│   ├── insights/     # Insights provider interface & implementations
│   └── shared/       # Shared models and types
```

## Code Style

### Python

- Follow PEP 8
- Use type hints
- Write docstrings for all public functions/classes
- Keep functions focused and small

### TypeScript/React

- Use TypeScript strict mode
- Follow React best practices
- Use functional components with hooks
- Write meaningful component and variable names

## Testing

Currently, there are no automated tests. This is a great area for contribution!

## Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Adding New ASR Providers

To add a new ASR provider:

1. Create a new class in `packages/asr/src/asr/`
2. Inherit from `AsrProvider`
3. Implement the `transcribe()` method
4. Return the standard format (list of segments with speaker, timestamps, text)

Example:

```python
from asr import AsrProvider

class MyAsrProvider(AsrProvider):
    def transcribe(self, audio_path: str) -> List[Dict]:
        # Your implementation
        return [
            {
                "speaker": "S1",
                "t_start": 0.0,
                "t_end": 5.0,
                "text": "Hello world"
            }
        ]
```

## Adding New Insight Providers

To add a new insight provider:

1. Create a new class in `packages/insights/src/insights/`
2. Inherit from `InsightProvider`
3. Implement the `analyze()` method
4. Return the standard insights format

## Questions?

Feel free to open an issue for any questions or suggestions!

