# LIRA - Language Intelligence for Recruiter Assessment

LIRA converts interview audio into structured insights using AI-powered transcription and analysis.

## Architecture

**Frontend** → **Backend** → **Deepgram (ASR + diarization)** → **OpenAI GPT** → **Structured Insights**

## Project Structure

```
lira/
├── apps/
│   ├── api/          # FastAPI backend
│   └── web/          # React (Vite) frontend
├── packages/
│   ├── asr/          # Deepgram ASR provider wrapper
│   ├── insights/     # OpenAI GPT analysis wrapper
│   └── shared/       # Shared models and types
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Deepgram API key
- OpenAI API key

### Backend Setup

```bash
cd apps/api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy .env.example to .env and add your API keys
cp .env.example .env  # On Windows: copy .env.example .env
# Edit .env and add your actual API keys

# Run the server
uvicorn main:app --reload
```

### Frontend Setup

```bash
cd apps/web
npm install
npm run dev
```

### Package Development

Each package in `packages/` can be installed in editable mode:

```bash
cd packages/asr
pip install -e .
```

## API Endpoints

### POST `/process-audio`
Upload audio file for processing.

**Request:** multipart/form-data with `file` field

**Response:**
```json
{
  "run_id": "uuid-string"
}
```

### GET `/runs/{run_id}`
Get processing status and results.

**Response:**
```json
{
  "status": "transcribing|analyzing|complete|error",
  "progress": "Status message",
  "transcript": [...],
  "insights": {...},
  "error": "error message if any"
}
```

## Job Statuses

- `uploading` - File is being uploaded
- `transcribing` - Deepgram is transcribing audio
- `analyzing` - OpenAI is analyzing transcript
- `complete` - Processing finished successfully
- `error` - An error occurred

## Language Support

LIRA supports English and Spanish interviews:
- **English**: Full transcription and insights in English
- **Español**: Full transcription and insights in Spanish

Users select the language during upload. The system uses:
- **Deepgram Nova-3** with language-specific parameters for accurate transcription
- **Speaker diarization** to identify different speakers
- **Language-aware GPT prompting** to generate insights in the same language

## Insights Structure

The AI-generated insights include:

- **Summary**: Key takeaways in bullet points and a comprehensive paragraph
- **Chapters**: Major conversation topics with timestamps
- **Technologies**: Mentioned tools/frameworks with context
- **Key Moments**: Notable demonstrations of candidate strengths or concerns
- **Recruiter Signals**: Communication style indicators (positive/negative/neutral)
- **Questions Asked**: Interviewer's questions extracted from the transcript with timestamps (NEW)

All insights are generated in the same language as the interview audio.

## Development Notes

- Currently uses in-memory storage for job state
- Single worker for background tasks
- No external queue system (Celery/Redis) yet
- No database yet
- **Timestamps**: All timestamps are stored and transmitted as numeric seconds (float). Only the UI formats them as "MM:SS" or "HH:MM:SS" for display. Key Moments and Recruiter Signals are automatically snapped to transcript segment boundaries. Technologies are aligned with actual transcript occurrences to eliminate hallucinations. See `docs/TIMESTAMP_FIX.md`, `docs/TIMESTAMP_SNAPPING.md`, and `docs/TECHNOLOGY_ALIGNMENT.md` for details.

## Future Enhancements

- [ ] Add Redis for job queue
- [ ] Add PostgreSQL for persistence
- [ ] Add authentication
- [ ] Add WebSocket for real-time updates
- [ ] Add export functionality
- [ ] Add multi-language support
