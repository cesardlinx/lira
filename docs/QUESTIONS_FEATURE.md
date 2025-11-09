# Questions Asked Feature - Implementation Guide

## Overview

The "Questions Asked" feature extracts interviewer questions from transcribed interviews and displays them with timestamps, allowing recruiters to quickly navigate to specific questions during review.

## Implementation Summary

### 1. TypeScript Types (`apps/web/src/types.ts`)

Added new `Question` interface:

```typescript
export interface Question {
  question: string;
  t_start: number;
}
```

Updated `Insights` interface to include `questions` array:

```typescript
export interface Insights {
  summary: Summary;
  chapters: Chapter[];
  technologies: Technology[];
  key_moments: KeyMoment[];
  recruiter_signals: RecruiterSignal[];
  questions: Question[];  // NEW
}
```

### 2. Insight Provider (`packages/insights/src/insights/openai_provider.py`)

#### Enhanced Language Instructions

Updated the language-specific instructions to include `questions` in the list of fields that must be in the correct language (English or Spanish).

#### Updated Prompt with Critical Instructions

Added critical instructions at the top of the prompt:
- Return output in the same language as the transcript
- Only include clearly asked questions by the interviewer
- Use the timestamp where the question begins
- Do not invent or guess
- Return strictly valid JSON

#### Questions Extraction Guidelines

Added dedicated "QUESTIONS ASKED" section in the prompt with detailed instructions:
- Identify the interviewer and extract questions verbatim or lightly cleaned
- Only include questions with explicit interrogative intent
- Infer interviewer via heuristics if not confidently determined
- Exclude candidate's clarifying questions
- Maximum 50 questions
- Questions must be in the SAME LANGUAGE as the transcript

#### JSON Schema

Added `questions` array to the expected JSON response structure:

```json
{
  "questions": [
    {
      "question": "What is your experience with Python?",
      "t_start": 45.0
    }
  ]
}
```

### 3. Frontend Component (`apps/web/src/components/insights/QuestionsSection.tsx`)

Created new component with:
- **Props**: `questions` array and `onSeek` callback
- **Empty State**: Shows "No interviewer questions detected" when array is empty
- **Question Items**: Each question displays:
  - Clickable timestamp button formatted as `[MM:SS]`
  - Question text
  - Hover effects for better UX

### 4. Insights Panel (`apps/web/src/components/InsightsPanel.tsx`)

Updated to:
- Import `QuestionsSection` component
- Render questions section at the end of insights (before transcript)
- Pass `questions` prop and `onSeek` callback

### 5. CSS Styling (`apps/web/src/App.css`)

Added comprehensive styles:

```css
.questions-list { /* Container for all questions */ }
.question-item { /* Individual question row */ }
.question-item .timestamp-button { /* Clickable timestamp */ }
.question-text { /* Question text styling */ }
.empty-message { /* Empty state message */ }
```

Styling features:
- Consistent with existing insights sections
- Hover effects on question items and timestamp buttons
- Responsive layout with flexbox
- Purple accent color (`#667eea`) for brand consistency

### 6. Unit Tests (`packages/insights/tests/test_openai_provider.py`)

Created comprehensive test suite:

1. **test_analyze_includes_questions_in_prompt**: Verifies "QUESTIONS ASKED" instructions are in prompt
2. **test_analyze_returns_questions_english**: Validates English questions structure and data types
3. **test_analyze_returns_questions_spanish**: Validates Spanish questions with language markers (¿)
4. **test_analyze_empty_questions_list**: Handles empty questions array gracefully
5. **test_analyze_validates_question_structure**: Ensures required fields are present
6. **test_analyze_openai_api_failure**: Tests error handling

Test setup:
- Uses `pytest` with mocking (`pytest-mock`)
- Mocks OpenAI client to avoid real API calls
- Tests both English and Spanish language conditioning

### 7. Package Updates (`packages/insights/setup.py`)

- Updated version to `0.2.0`
- Updated description to include "questions extraction"
- Added test dependencies:
  - `pytest>=7.4.0`
  - `pytest-mock>=3.12.0`
- Updated OpenAI requirement to `>=1.12.0`

### 8. Documentation (`README.md`)

Added new "Insights Structure" section documenting all insight fields including:
- Summary
- Chapters
- Technologies
- Key Moments
- Recruiter Signals
- **Questions Asked** (marked as NEW)

## Language Support

The questions feature fully supports both English and Spanish:

### English
- Questions extracted in English
- Example: "What is your experience with Python?"
- Prompt instructs model to respond in English

### Spanish
- Questions extracted in Spanish
- Example: "¿Cuál es tu experiencia con Python?"
- Prompt instructs model to respond in Spanish (Español)
- Uses Spanish question markers (¿ and ?)

## API Contract

The insights object returned by the API now includes:

```json
{
  "summary": { ... },
  "chapters": [ ... ],
  "technologies": [ ... ],
  "key_moments": [ ... ],
  "recruiter_signals": [ ... ],
  "questions": [
    {
      "question": "What is your experience with Python?",
      "t_start": 45.0
    },
    {
      "question": "Can you explain your approach to testing?",
      "t_start": 120.5
    }
  ]
}
```

## User Experience

1. **Upload**: User uploads interview audio and selects language
2. **Processing**: Backend transcribes and analyzes the interview
3. **Results**: Frontend displays insights including questions
4. **Navigation**: User clicks timestamp buttons to seek to specific questions in the audio

### Empty State

If no questions are detected (e.g., statement-only interview or unclear interviewer role), the UI displays:
> "No interviewer questions detected."

## Testing the Feature

### Backend Tests

```bash
cd packages/insights
pip install -e ".[test]"
pytest tests/test_openai_provider.py -v
```

### Manual Testing

1. Upload an interview audio file with clear interviewer questions
2. Wait for processing to complete
3. Verify "Questions Asked" section appears in insights
4. Click timestamp buttons to verify audio seeking works
5. Test with both English and Spanish interviews

## Future Enhancements

Potential improvements:
- [ ] Distinguish between technical and behavioral questions
- [ ] Add question category tags (e.g., "Technical", "Behavioral", "Cultural")
- [ ] Support multi-language interviews (code-switching)
- [ ] Add confidence scores for question extraction
- [ ] Allow manual editing/addition of questions
- [ ] Export questions as a separate list

## Troubleshooting

### Questions Array is Empty

**Possible causes:**
- Interview has no clear questions (all statements)
- Interviewer role cannot be determined
- Transcript quality is poor

**Solutions:**
- Ensure audio quality is good
- Verify speaker diarization is working
- Check transcript for question marks and question words

### Questions in Wrong Language

**Possible causes:**
- Language parameter not passed correctly
- LLM not following language instructions

**Solutions:**
- Verify language is correctly set in API request
- Check prompt includes language conditioning
- Try with a clearer interview audio

### Timestamps Not Seeking

**Possible causes:**
- Audio player not receiving seek command
- `onSeek` callback not connected

**Solutions:**
- Verify `onSeek` prop is passed to QuestionsSection
- Check audio player implementation
- Test with browser console for errors

