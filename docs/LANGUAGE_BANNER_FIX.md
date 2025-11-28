# Language Banner Fix - Documentation

## Problem

The language banner ("Language: English" / "Idioma: Español") was disappearing 1-2 seconds after opening a run from history.

### Symptoms
- Click a run from history → Language banner appears
- After ~2 seconds → Banner disappears
- Banner should remain visible permanently while viewing the run

---

## Root Cause Analysis

### The Issue

The app has two data flows:

1. **Initial Load** (when clicking a run from history):
   - Calls `GET /runs/{id}/detail` 
   - Returns `RunDetail` with full data **including language**
   - Sets `jobState` with language ✅

2. **Polling** (every 2 seconds for live updates):
   - Calls `GET /runs/{id}` (status endpoint)
   - Returns `JobStatus` **WITHOUT language** ❌
   - Overwrites `jobState`, removing language ❌

### The Code Path

**Frontend (App.tsx):**

```typescript
// Line 112-152: loadHistoricalRun()
const data: RunDetail = await response.json();
setJobState({
  status: data.status,
  progress: "...",
  language: data.language,  // ✅ Sets language initially
  // ...
});

// Line 30-51: Polling effect
useEffect(() => {
  const interval = setInterval(async () => {
    const data: JobState = await response.json();
    setJobState(data);  // ❌ Overwrites entire state
    // If data doesn't have language, it's lost!
  }, 2000);
}, [runId]);
```

**Backend (main.py):**

```python
# Line 77-84: JobStatus model
class JobStatus(BaseModel):
    status: str
    progress: str
    transcript: list | None = None
    insights: dict | None = None
    error: str | None = None
    # ❌ language field was MISSING
```

### Timeline

```
0s:   Load run from history
      → Calls /runs/{id}/detail
      → Sets jobState with language ✅
      → Banner appears ✅

2s:   Polling effect triggers
      → Calls /runs/{id}
      → Gets JobStatus WITHOUT language
      → Overwrites jobState
      → language = undefined ❌
      → Banner disappears ❌

4s:   Polling continues...
      → Banner stays hidden ❌
```

---

## The Fix

### 1. Added `language` field to `JobStatus` model

**File:** `apps/api/main.py`

**Change:**
```python
class JobStatus(BaseModel):
    """Job status response model"""

    status: str
    progress: str
    transcript: list | None = None
    insights: dict | None = None
    error: str | None = None
    language: str | None = None  # ✅ ADDED
```

### 2. Return language from in-memory JOBS

**File:** `apps/api/main.py`

**Change:**
```python
# Check in-memory JOBS first for live progress
if run_id in JOBS:
    job = JOBS[run_id]
    return JobStatus(
        status=job["status"],
        progress=job["progress"],
        transcript=job.get("transcript"),
        insights=job.get("insights"),
        error=job.get("error"),
        language=job.get("language"),  # ✅ ADDED
    )
```

### 3. Return language from database

**File:** `apps/api/main.py`

**Change:**
```python
# Fall back to database for completed runs
return JobStatus(
    status=db_run.status,
    progress=f"Run {db_run.status}",
    transcript=transcript,
    insights=insights,
    error=db_run.error_message,
    language=db_run.language,  # ✅ ADDED
)
```

---

## Verification

### Frontend Already Ready

The frontend `JobState` interface **already had** the optional `language` field:

```typescript
// apps/web/src/types.ts
export interface JobState {
  status: JobStatus;
  progress: string;
  transcript?: TranscriptSegment[];
  insights?: Insights;
  error?: string;
  language?: Language;  // ✅ Already present
}
```

### Backend Already Stores Language

The `JOBS` dict **already stored** language when processing uploads:

```python
# apps/api/main.py line 169
JOBS[run_id] = {
    "status": "uploading",
    "progress": "File uploaded successfully",
    "language": language,  # ✅ Already present
    "transcript": None,
    "insights": None,
}
```

**The only issue was:** The `JobStatus` response model didn't include language, so it wasn't being returned to the frontend during polling.

---

## How It Works Now

### New Timeline

```
0s:   Load run from history
      → Calls /runs/{id}/detail
      → Sets jobState with language ✅
      → Banner appears ✅

2s:   Polling effect triggers
      → Calls /runs/{id}
      → Gets JobStatus WITH language ✅
      → Updates jobState
      → language persists ✅
      → Banner stays visible ✅

4s:   Polling continues...
      → Banner remains visible ✅
      
∞:    Until user navigates away
      → Banner always visible ✅
```

### Data Flow Diagram

```
┌─────────────────────────────────────────┐
│  User clicks run from history           │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  GET /runs/{id}/detail                  │
│  Returns: RunDetail (with language)     │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  setJobState({ language: "en", ... })   │
│  Banner renders: "Language: English"    │
└─────────────┬───────────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  Every 2 seconds    │
    └─────────┬───────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  GET /runs/{id}                         │
│  Returns: JobStatus (NOW with language) │✅
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  setJobState({ language: "en", ... })   │
│  Banner stays: "Language: English"      │✅
└─────────────┬───────────────────────────┘
              │
              ▼
          (repeats)
```

---

## Acceptance Criteria

✅ **Banner appears immediately** when opening a run  
✅ **Banner stays visible** indefinitely  
✅ **No flickering or disappearing** after 1-2 seconds  
✅ **Works for both English and Spanish** runs  
✅ **Banner hides** when navigating back to "All Runs"  
✅ **Switching runs** shows the new run's language  
✅ **No dependency on processing status** (works for complete runs)

---

## Testing

### Test Case 1: Load Historical Run (English)

1. Open app → See history
2. Click an English run
3. **Verify:** "Language: English" appears
4. Wait 10+ seconds
5. **Verify:** Banner still visible ✅

### Test Case 2: Load Historical Run (Spanish)

1. Open app → See history
2. Click a Spanish run
3. **Verify:** "Idioma: Español" appears
4. Wait 10+ seconds
5. **Verify:** Banner still visible ✅

### Test Case 3: Switch Between Runs

1. Click English run → "Language: English" ✅
2. Click "← Back to all runs"
3. Click Spanish run → "Idioma: Español" ✅
4. Banner changes correctly ✅

### Test Case 4: New Upload (Live Processing)

1. Upload new file (language: English)
2. **Verify:** "Language: English" appears during processing
3. Wait for completion
4. **Verify:** Banner still visible after completion ✅

### Test Case 5: Navigate Away

1. Open a run → Banner visible
2. Click "Process Another File"
3. **Verify:** Banner hidden (back to home view) ✅

---

## Files Modified

### Backend
- ✅ `apps/api/main.py`:
  - Added `language` field to `JobStatus` model
  - Updated `get_run_status()` to return language from JOBS
  - Updated `get_run_status()` to return language from database

### Frontend
- ✅ No changes needed (already had language support)

---

## Summary

**Problem:** Language banner disappeared due to polling overwriting state without language.

**Solution:** Added `language` field to `JobStatus` response model so it's preserved during polling.

**Result:** Language banner now stays visible permanently while viewing any run.

**Impact:** Minimal, single-field addition to existing model. No breaking changes.

---

## Related Files

- `apps/api/main.py` - Backend API with JobStatus model
- `apps/web/src/App.tsx` - Frontend with polling and banner rendering
- `apps/web/src/types.ts` - TypeScript type definitions
- `apps/api/db.py` - Database model (Run table includes language)

---

## Future Considerations

This fix is solid and handles the immediate issue. However, for future improvements:

1. **Reduce Polling Frequency:** Once a run is complete, we don't need to poll every 2 seconds. Consider:
   - Stopping polling when `status === "complete" || status === "error"`
   - Using WebSockets for real-time updates instead of polling

2. **Optimize State Updates:** Instead of replacing entire `jobState`, consider merging:
   ```typescript
   setJobState(prev => ({
     ...prev,
     ...newData,
     language: prev?.language || newData.language
   }));
   ```

3. **Separate Concerns:** Consider splitting live processing state from historical run state:
   ```typescript
   const [liveProgress, setLiveProgress] = useState(...);
   const [runData, setRunData] = useState(...);
   ```

But the current fix solves the immediate problem cleanly! ✅

