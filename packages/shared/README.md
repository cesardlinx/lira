# LIRA Shared Package

Shared models and types used across LIRA applications.

## Contents

- **Python Models** (`src/shared/models.py`) - Pydantic models for backend
- **TypeScript Types** (`types.ts`) - TypeScript definitions for frontend

## Python Usage

```python
from shared import TranscriptSegment, Insights, JobState

segment = TranscriptSegment(
    speaker="S1",
    t_start=0.0,
    t_end=5.0,
    text="Hello, welcome to the interview."
)
```

## TypeScript Usage

```typescript
import type { JobState, Insights } from '@lira/shared/types';

const jobState: JobState = {
  status: "complete",
  progress: "Processing complete!",
  transcript: [...],
  insights: {...}
};
```

## Installation

For Python development:
```bash
pip install -e .
```

For TypeScript, copy `types.ts` to your frontend project or set up a workspace reference.

