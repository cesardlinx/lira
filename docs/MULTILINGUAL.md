# Multilingual Support in LIRA

LIRA is designed to support multiple languages for interview transcription and analysis, currently focusing on English and Spanish. This document outlines the implementation details for multilingual support.

## Supported Languages

- **English (en)**: Default language for transcription and insights.
- **Spanish (es)**: Full transcription and insights in Spanish.

## Architecture Overview

The multilingual support is integrated across the frontend, backend API, ASR provider (Deepgram), and Insight provider (OpenAI GPT).

### 1. Frontend (React + Vite)

- **Language Selector**: A dropdown menu is added to the upload form, allowing users to select the interview language (English or Español).
- **Default Language**: "English" is pre-selected by default.
- **Form Data**: The selected language is included in the `FormData` sent to the `/process-audio` endpoint.
- **Display Language**: The chosen language is displayed in the results section as a small badge (e.g., "Language: English" or "Idioma: Español").

**Files:**
- `apps/web/src/types.ts` - Added `Language` type and `language` field to `JobState`
- `apps/web/src/App.tsx` - Added language state and passed to upload section
- `apps/web/src/components/UploadSection.tsx` - Added language selector dropdown
- `apps/web/src/App.css` - Added styles for language selector and display

### 2. Backend API (FastAPI)

- **`/process-audio` Endpoint**:
    - Accepts a `language` field in the request body (values: "en" or "es").
    - **Validation**: If the `language` field is not provided or is invalid, it defaults to "en".
    - **Job State**: The selected language is stored in the `JOBS[run_id]` dictionary, making it available for subsequent status checks via `GET /runs/{id}`.
- **Pipeline Integration**: The `run_pipeline` function receives the `language` parameter and passes it to both the ASR and Insight providers.

**Files:**
- `apps/api/main.py` - Updated to accept and validate `language` parameter
- `apps/api/pipeline.py` - Updated to pass language to both providers

### 3. ASR Provider (Deepgram)

- **Deepgram Model**: Instead of selecting different models by name (e.g., `nova-2` vs `nova-2-es`), the system now consistently uses `model="nova-3"`.
- **Language Parameter**: The `language` parameter is explicitly passed to Deepgram's `transcribe_file` method, with `dg_language` set to "en" or "es" based on user selection.
- **Features Enabled**:
    - `diarize=True`: Enables speaker identification (S1, S2, etc.).
    - `utterances=True`: Ensures segments with speaker labels and timestamps are returned.
    - `smart_format=True`: Improves readability and formatting of the transcript.
    - `detect_language=False`: Automatic language detection is disabled, as the user explicitly chooses the language.
- **Output Format**: The transcript is parsed into our standard format: `[{ speaker, t_start, t_end, text }, ...]`.

**Files:**
- `packages/asr/src/asr/provider.py` - Updated interface to include `language` parameter
- `packages/asr/src/asr/deepgram_provider.py` - Updated to use nova-3 with explicit language parameter
- `packages/asr/README.md` - Updated documentation
- `packages/asr/setup.py` - Updated version and added test dependencies
- `packages/asr/tests/test_deepgram_provider.py` - Added unit tests for language mapping

### 4. Insight Provider (OpenAI GPT)

- **Language-Aware Prompting**: The `analyze()` method receives the selected `language` parameter.
- **Prompt Instructions**: The OpenAI prompt is dynamically conditioned with clear instructions at the top, telling the model to produce output (summary, chapters, technologies, key moments, recruiter signals) entirely in the specified language.
- **JSON Schema**: The output JSON schema remains identical, only the language of the string values changes.

**Files:**
- `packages/insights/src/insights/provider.py` - Updated interface to include `language` parameter
- `packages/insights/src/insights/openai_provider.py` - Updated to include language-specific prompt instructions

## Testing and Verification

To ensure correct multilingual functionality:

### Spanish Interview
1. Select "Español" in the UI.
2. Upload a Spanish audio file.
3. Verify that Deepgram is called with `model="nova-3"` and `language="es"`.
4. Confirm that the transcript displays accurate Spanish words, punctuation, and speaker labels.
5. Check that all insights (summary, chapters, etc.) are returned in Spanish.

### English Interview
1. Select "English" in the UI.
2. Upload an English audio file.
3. Verify that the behavior remains as before (correct English transcript and insights).

### Unit Tests

Run the ASR provider tests:
```bash
cd packages/asr
pip install -e ".[test]"
pytest tests/
```

Tests verify:
- Correct model (`nova-3`) and language parameter mapping
- English and Spanish language handling
- Error handling (file not found, API failures, timeouts)
- Invalid language codes default to English

## Implementation Details

### Language Mapping

The system uses a simple mapping:
```python
dg_language = "es" if language == "es" else "en"
```

Any language code other than "es" defaults to "en" (English).

### API Flow

1. **User uploads file** → Selects language from dropdown
2. **Frontend** → Sends `FormData` with file and language to `/process-audio`
3. **Backend API** → Validates language, stores in job state, starts background task
4. **Pipeline** → Passes language to ASR and Insights providers
5. **ASR Provider** → Calls Deepgram with `model="nova-3"` and explicit `language`
6. **Insights Provider** → Builds language-specific prompt for OpenAI
7. **Results** → Returned with all content in the selected language

## Future Enhancements (Out of Scope for now)

- Support for `language=multi` for code-switching scenarios
- Additional language support beyond English and Spanish
- Automatic language detection option
- Per-chapter language switching for multilingual interviews
- Language-specific formatting and cultural considerations
