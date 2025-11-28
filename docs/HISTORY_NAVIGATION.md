# History Navigation - Implementation Guide

## Overview

Successfully integrated the RunHistorySection component into the main App flow with seamless navigation between home/upload view and run results view.

---

## 🎯 Two Main Views

### 1. Home/Upload View (`runId === null`)
**Shows:**
- LIRA header
- "Upload Interview Audio" section with file chooser
- **Run History** section showing all previous runs

**When visible:**
- On initial page load
- After clicking "← Back to all runs"
- After clicking "Process Another File"

### 2. Run Results View (`runId !== null`)
**Shows:**
- "← Back to all runs" button (NEW)
- Processing Status stepper
- Language indicator
- Audio Player
- Insights (summary, chapters, questions, key moments, recruiter signals, technologies)
- Transcript
- "Process Another File" button

**When visible:**
- After uploading and processing a new file
- After clicking a run from history

---

## 🔄 Navigation Flow

```
┌─────────────────────────────────────────┐
│       Home/Upload View                  │
│                                         │
│  - Upload Interface                     │
│  - Run History List                     │
│    • Click run → loadHistoricalRun()    │
└─────────────────────────────────────────┘
                    ↓
                    ↓ (setRunId)
                    ↓
┌─────────────────────────────────────────┐
│       Run Results View                  │
│                                         │
│  ← Back to all runs (handleBackToRuns) │
│                                         │
│  - Processing Status                    │
│  - Audio Player                         │
│  - Insights                             │
│  - Transcript                           │
│  - Process Another File                 │
└─────────────────────────────────────────┘
                    ↓
                    ↓ (setRunId(null))
                    ↓
              Back to Home
```

---

## 📝 Implementation Details

### 1. Updated App.tsx

#### State Management
```typescript
// Main navigation state
const [runId, setRunId] = useState<string | null>(null)

// When runId is null → Home view
// When runId is set → Results view
```

#### New Function: `loadHistoricalRun()`
```typescript
const loadHistoricalRun = async (historicalRunId: string) => {
  // 1. Fetch full run details from GET /runs/{id}/detail
  const response = await fetch(`${API_BASE_URL}/runs/${historicalRunId}/detail`)
  const data: RunDetail = await response.json()
  
  // 2. Populate jobState with historical data
  setJobState({
    status: data.status,
    progress: data.status === "complete" ? "Processing complete!" : `Run ${data.status}`,
    transcript: data.transcript,
    insights: data.insights,
    error: data.error,
    language: data.language,
  })
  
  // 3. Set runId to show results view
  setRunId(data.id)
  
  // 4. Set audio URL for playback
  if (data.audio_path) {
    audioUrlRef.current = `${API_BASE_URL}/audio/${data.id}`
  }
}
```

#### Renamed: `handleReset()` → `handleBackToRuns()`
```typescript
const handleBackToRuns = () => {
  setFile(null)
  setLanguage("en")
  setRunId(null)        // ← Triggers view switch
  setJobState(null)
  // Clean up audio URL
}
```

#### JSX Changes

**Home View:**
```tsx
{!runId ? (
  <>
    <UploadSection {...props} />
    <RunHistorySection 
      onSelectRun={loadHistoricalRun}
      currentRunId={runId}
    />
  </>
) : (
  // Results view...
)}
```

**Results View:**
```tsx
<div className="results-section">
  {/* NEW: Back button */}
  <button onClick={handleBackToRuns} className="back-button">
    ← Back to all runs
  </button>
  
  <ProgressIndicator {...} />
  {/* ... rest of results ... */}
  
  {/* Updated button */}
  <button onClick={handleBackToRuns} className="reset-button">
    Process Another File
  </button>
</div>
```

### 2. Backend Audio Serving (`apps/api/main.py`)

#### New Endpoint: `GET /audio/{run_id}`
```python
@app.get("/audio/{run_id}")
async def get_audio(run_id: str, db: Session = Depends(get_db)):
    """Serve audio file for a run"""
    db_run = db.query(Run).filter(Run.id == run_id).first()
    if not db_run or not db_run.audio_path:
        raise HTTPException(status_code=404, detail="Audio not found")
    
    audio_path = Path(db_run.audio_path)
    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found on disk")
    
    return FileResponse(audio_path)
```

**Features:**
- Serves audio files from disk
- Checks database for audio path
- Returns 404 if file deleted
- Used by frontend audio player for historical runs

#### Updated: `DELETE /runs/{run_id}`
```python
@app.delete("/runs/{run_id}")
async def delete_run(run_id: str, db: Session = Depends(get_db)):
    """Delete run from database and disk"""
    # Delete from database
    db_run = db.query(Run).filter(Run.id == run_id).first()
    if db_run:
        # Clean up audio file
        if db_run.audio_path:
            Path(db_run.audio_path).unlink(missing_ok=True)
        db.delete(db_run)
        db.commit()
    
    # Also remove from in-memory JOBS
    if run_id in JOBS:
        # Clean up any files
        del JOBS[run_id]
```

### 3. Styling (`apps/web/src/App.css`)

**Back Button:**
```css
.back-button {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.8);
  padding: 0.5rem 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
  /* Hover: slight highlight + translate left */
}
```

---

## 🎬 User Experience Flow

### Scenario 1: First Time User

1. **Open app** → See upload section + empty history
2. **Upload audio** → Processing starts, shows results view
3. **Processing completes** → Full insights displayed
4. **Click "Process Another File"** → Back to home view
5. **See history** → Previous run now listed

### Scenario 2: Returning User

1. **Open app** → See upload section + history with previous runs
2. **Click a run from history** → Loads that run's results
3. **View insights** → All data displayed, audio playable
4. **Click "← Back to all runs"** → Return to home
5. **Upload new file** → Process and view results
6. **Click "Process Another File"** → Back to home with updated history

### Scenario 3: Multiple Runs

1. Process several interviews
2. History shows all of them, newest first
3. Click any to view
4. Navigate back and forth freely
5. All data persists across page refreshes

---

## 🔑 Key Implementation Details

### State-Driven View Switching

```typescript
// Simple boolean check
{!runId ? <HomeView /> : <ResultsView />}

// runId === null → Home
// runId !== null → Results
```

### Loading Historical Runs

**API Call:**
```
GET /runs/{id}/detail
→ Returns: metadata + transcript + insights + audio_path
```

**State Update:**
```typescript
setJobState(historicalData)  // Populate insights
setRunId(historicalId)       // Switch to results view
audioUrlRef.current = url    // Set audio source
```

### Audio Playback for Historical Runs

**Frontend:**
```typescript
audioUrlRef.current = `${API_BASE_URL}/audio/${data.id}`
```

**Backend:**
```
GET /audio/{run_id}
→ FileResponse(audio_path)
```

---

## ✅ Acceptance Criteria

All requirements met:

1. ✅ **Home page shows history**
   - Upload section at top
   - Run History section below
   - All previous runs listed

2. ✅ **Click run from history**
   - Loads full data from database
   - Shows Processing Status, Audio Player, Insights, Transcript
   - All timestamps work
   - Audio playback works (if file exists)

3. ✅ **"Back to runs" button**
   - Visible on results view
   - Returns to home/history
   - Clears current run state

4. ✅ **"Process Another File" button**
   - Works as before
   - Returns to home/history
   - Same as "Back to runs"

5. ✅ **Live processing unchanged**
   - Upload → Transcribe → Analyze → Complete
   - Shows results automatically
   - Persists to database

6. ✅ **Persistence works**
   - Refresh page → history still there
   - Click any run → full data loads
   - No data loss

---

## 🎨 UI Elements

### Back Button
- **Location**: Top of results view
- **Label**: "← Back to all runs"
- **Style**: Subtle ghost button with left arrow
- **Hover**: Translates left slightly
- **Color**: White/purple on dark background

### History Section
- **Location**: Below upload on home view
- **Features**:
  - List of all runs (newest first)
  - Status badges (complete/error/processing)
  - Language badges (EN/ES)
  - Date/time stamps
  - Click to load
  - Refresh button
  - Scrollable (max 400px)
  - Active run highlighting

---

## 📦 Files Modified

### Backend
- ✅ `apps/api/main.py` - Added audio serving endpoint, updated delete

### Frontend
- ✅ `apps/web/src/App.tsx` - Integrated history, added navigation
- ✅ `apps/web/src/App.css` - Added back button styling

---

## 🚀 Testing

### 1. Start Application
```bash
# Backend
cd apps/api
uvicorn main:app --reload

# Frontend
cd apps/web
npm run dev
```

### 2. Test Flow

**Test 1: New Upload**
1. Open app → See upload + empty history
2. Upload audio → Automatically shows results
3. View all insights
4. Click "Back to all runs" → Return to home
5. History now shows the processed run

**Test 2: Load Historical Run**
1. Open app → See history with previous runs
2. Click a run → Loads full results
3. Audio plays correctly
4. All insights display
5. Click "Process Another File" → Back to home

**Test 3: Multiple Runs**
1. Process 3-4 files
2. History shows all of them
3. Click each one → Loads correctly
4. Navigate back and forth
5. Refresh page → All still there

---

## 🎯 Result

Complete navigation system between home and results views:

✅ **Home view** - Upload + History in one place  
✅ **Results view** - Full analysis with back button  
✅ **Click to load** - Any historical run  
✅ **Audio playback** - Works for historical runs  
✅ **Smooth navigation** - Back and forth seamlessly  
✅ **Persistence** - Survives refresh  
✅ **Beautiful UI** - Status badges, language indicators  

The history and navigation system is fully functional! 🎉

