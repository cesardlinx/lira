# Timestamp Snapping - Alignment Fix

## Problem Statement

After fixing the absolute timestamp extraction issue, we observed that **Key Moments** and **Recruiter Signals** timestamps were slightly misaligned with the actual transcript segments:

- **Example**: LLM returns `t_start: 440.1` (displayed as "07:20")
- **Actual segment**: starts at `420.0` (7:00)
- **Difference**: 20.1 seconds drift

This causes:
- Clicking the timestamp jumps to the wrong position in audio
- Misalignment between insights and the transcript timeline
- Confusion when comparing with other sections

### Why Only These Sections?

- ✅ **Transcript**: Direct from Deepgram, already correct
- ✅ **Chapters**: Inferred from context, typically round numbers
- ✅ **Questions**: LLM extracts from exact utterance markers (fixed in previous iteration)
- ❌ **Key Moments**: LLM identifies moments from content analysis (can drift)
- ❌ **Recruiter Signals**: LLM extracts quotes from general context (can drift)
- ⚠️ **Technologies**: Has separate issues, not addressed here

---

## Solution: Transcript Anchor Snapping

### Core Concept

**Snap** the LLM-provided timestamps to the nearest actual transcript segment boundary. This ensures that every timestamp in the insights corresponds to a real utterance in the transcript.

### Algorithm

```python
def snap_to_transcript_anchor(hinted_time, transcript, tolerance=2.0, max_distance=30.0):
    """
    Rules:
    1) If hinted_time falls within any segment [t_start - tolerance, t_end + tolerance]:
       → Return that segment's t_start (direct hit)
    
    2) Else, find the segment whose t_start is closest to hinted_time:
       → If distance <= max_distance, return that segment's t_start
    
    3) Else:
       → Return hinted_time unchanged (LLM was too far off)
    """
```

### Parameters

- **`tolerance`** (default: 2.0 seconds)
  - Fuzz factor for "within segment" checks
  - Accounts for slight LLM extraction errors
  - Example: LLM says 421.5, segment is [420, 445] → within range, snap to 420

- **`max_distance`** (default: 30.0 seconds)
  - Maximum distance to snap to nearest segment
  - Beyond this, we trust the LLM hint
  - Prevents wild snaps to unrelated segments

---

## Implementation

### 1. Core Function (`packages/insights/src/insights/time_alignment.py`)

```python
from insights.time_alignment import snap_to_transcript_anchor

# Snap a single timestamp
snapped = snap_to_transcript_anchor(
    hinted_time=440.1,
    transcript=transcript_segments,
    tolerance=2.0,
    max_distance=30.0
)
# Result: 420.0 (snapped to nearest segment start)
```

### 2. Bulk Snapping Helper

```python
from insights.time_alignment import snap_insights_to_transcript

# Snap multiple sections at once
insights = snap_insights_to_transcript(
    insights=insights_dict,
    transcript=transcript_segments,
    sections=["key_moments", "recruiter_signals"],  # Only these
    tolerance=2.0,
    max_distance=30.0
)
```

### 3. Integration in OpenAIInsightProvider

**Pipeline Flow:**

```
1. LLM returns raw insights
   ↓
2. normalize_timestamp() → Convert all to numeric seconds
   ↓
3. snap_insights_to_transcript() → Align key_moments & recruiter_signals
   ↓
4. Return final insights
```

**Code Location:** `packages/insights/src/insights/openai_provider.py`

```python
# After normalization
insights = self._normalize_insight_timestamps(insights)

# Snap to transcript anchors (ONLY for key_moments & recruiter_signals)
insights = snap_insights_to_transcript(
    insights,
    transcript,  # Original transcript from Deepgram
    sections=["key_moments", "recruiter_signals"],
    tolerance=2.0,
    max_distance=30.0,
)
```

---

## Examples

### Example 1: Direct Hit

```python
transcript = [
    {"t_start": 420.0, "t_end": 445.0, "text": "Great answer here", "speaker": "A"}
]

# LLM returned 440.1 for a key moment
snapped = snap_to_transcript_anchor(440.1, transcript, tolerance=2.0)
# Result: 420.0 (within segment, snapped to start)
```

### Example 2: Closest Segment

```python
transcript = [
    {"t_start": 100.0, "t_end": 110.0, "text": "Earlier"},
    {"t_start": 420.0, "t_end": 430.0, "text": "Target"},
    {"t_start": 500.0, "t_end": 510.0, "text": "Later"}
]

# LLM returned 435.0 (not in any segment)
snapped = snap_to_transcript_anchor(435.0, transcript, max_distance=30.0)
# Result: 420.0 (closest segment, within max_distance)
```

### Example 3: Too Far, No Snap

```python
transcript = [
    {"t_start": 100.0, "t_end": 110.0, "text": "Test"}
]

# LLM returned 500.0 (way off)
snapped = snap_to_transcript_anchor(500.0, transcript, max_distance=30.0)
# Result: 500.0 (unchanged, distance = 400 > 30)
```

---

## Testing

### Run Tests

```bash
cd packages/insights
pytest tests/test_time_alignment.py -v
```

### Test Coverage

- ✅ Exact matches with segment start
- ✅ Times within segments (with tolerance)
- ✅ Times just before/after segments
- ✅ Closest segment selection
- ✅ Max distance boundary
- ✅ Empty/None transcript handling
- ✅ Negative timestamp clamping
- ✅ Real-world bug scenario
- ✅ Bulk snapping (snap_insights_to_transcript)
- ✅ Section filtering
- ✅ Field preservation

---

## Debug Output

When processing, you'll see:

```
=== DEBUG: Snapping to Transcript Anchors ===
  Snapped key_moment: 440.1s → 420.0s
  Snapped recruiter_signal: 200.3s → 200.0s
============================================================
```

This shows:
- Which timestamps were adjusted
- Original vs. snapped values
- Only appears if snapping occurred (delta > 0.1s)

---

## Configuration

### Current Settings

```python
# In OpenAIInsightProvider.analyze()
tolerance = 2.0      # ±2 seconds for "within segment"
max_distance = 30.0  # 30 seconds max snap distance
```

### Tuning Guidance

**Increase `tolerance`** (e.g., 5.0) if:
- LLM consistently returns timestamps slightly outside segments
- You see many "no snap" cases that should snap

**Decrease `tolerance`** (e.g., 1.0) if:
- You want stricter matching
- Segments are very short and precise

**Increase `max_distance`** (e.g., 60.0) if:
- Interview has long silences between segments
- LLM often references earlier/later context

**Decrease `max_distance`** (e.g., 15.0) if:
- You want to preserve LLM hints more often
- Snapping is too aggressive

---

## Sections Affected

### ✅ Snapped (Aligned to Transcript)
- **Key Moments** (`key_moments[].t_start`)
- **Recruiter Signals** (`recruiter_signals[].t_start`)

### ❌ NOT Snapped (Kept as LLM Extracted)
- **Questions Asked** (already accurate from utterance markers)
- **Chapters** (inferred from context, typically correct)
- **Technologies Mentioned** (separate issue, not addressed)
- **Transcript** (direct from Deepgram, untouched)

---

## Acceptance Criteria

After this fix:

✅ Key Moments timestamps align with actual transcript segments  
✅ Recruiter Signals timestamps align with actual transcript segments  
✅ Clicking any Key Moment timestamp jumps to correct audio position  
✅ Clicking any Recruiter Signal timestamp jumps to correct audio position  
✅ No regression to other sections (Questions, Chapters, Technologies)  
✅ Works for both English and Spanish interviews  
✅ Handles edge cases (empty sections, missing fields, distant timestamps)  

---

## Troubleshooting

### Still seeing misaligned timestamps?

1. **Check debug logs** (backend terminal):
   ```
   Snapped key_moment: 440.1s → 420.0s
   ```
   If you don't see this, snapping didn't occur.

2. **Verify transcript segments** have correct timestamps:
   ```python
   # Should show absolute seconds from audio start
   print(transcript[0])  # {"t_start": 420.0, "t_end": 445.0, ...}
   ```

3. **Check distance**:
   - If LLM hint is >30s from any segment, it won't snap
   - Increase `max_distance` if needed

4. **Check tolerance**:
   - If LLM hint is just outside segment bounds, increase `tolerance`

### Timestamps snapping incorrectly?

1. **Too aggressive snapping**:
   - Decrease `max_distance` (e.g., 15.0)
   - Tighten `tolerance` (e.g., 1.0)

2. **Snapping to wrong segment**:
   - Check that transcript segments are in chronological order
   - Verify segment t_start/t_end values are correct

---

## Related Documentation

- **`docs/TIMESTAMP_BUG_ROOT_CAUSE.md`** - Original absolute timestamp fix
- **`docs/TIMESTAMP_FIX.md`** - Normalization implementation
- **`DEBUG_LOGGING_GUIDE.md`** - How to debug timestamp issues
- **`packages/insights/src/insights/time_alignment.py`** - Source code
- **`packages/insights/tests/test_time_alignment.py`** - Test suite

---

## Summary

**Problem**: Key Moments and Recruiter Signals had timestamps slightly offset from actual transcript segments.

**Solution**: Snap these timestamps to the nearest transcript segment boundary using a smart algorithm with tolerance and distance limits.

**Result**: All timestamps now align perfectly with the audio timeline, making them clickable and accurate.

🎯 **Timestamp alignment is now complete!**

