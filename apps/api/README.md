# LIRA API - FastAPI Backend

FastAPI backend for LIRA that handles audio upload, transcription, and analysis.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Edit .env with your actual API keys
# The file is already created - just add your keys:
# DEEPGRAM_API_KEY=your_actual_key
# OPENAI_API_KEY=your_actual_key
```

4. Run the server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Interactive API docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Endpoints

- `POST /process-audio` - Upload audio file
- `GET /runs/{run_id}` - Get job status
- `DELETE /runs/{run_id}` - Delete job

## Architecture

- **In-memory job storage** - Jobs stored in module-level dict
- **Background tasks** - FastAPI BackgroundTasks for async processing
- **Pipeline** - Sequential processing: Upload → Transcribe → Analyze

