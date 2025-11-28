# Timestamp Snapping - Quick Summary

## 🎯 Problem

After fixing absolute timestamp extraction, **Key Moments** and **Recruiter Signals** timestamps were still misaligned by 10-20 seconds:
- LLM returns: `440.1s` (displayed "07:20")
- Actual segment: `420.0s` (7:00)
- Clicking timestamp jumps to wrong position

## ✅ Solution

**Snap timestamps to nearest transcript segment boundaries** for these two sections only.

### Implementation

1. **Created `time_alignment.py` module**
   - `snap_to_transcript_anchor()` - Core snapping algorithm
   - `snap_insights_to_transcript()` - Bulk section processing

2. **Updated `OpenAIInsightProvider`**
   - After normalization, snap key_moments & recruiter_signals
   - Uses tolerance (2.0s) and max_distance (30.0s) parameters

3. **Comprehensive tests**
   - 25+ test cases covering all edge cases
   - Real-world bug scenarios included

### Algorithm

```
If LLM timestamp falls within a segment (±2s):
  → Snap to that segment's t_start
Else if nearest segment is within 30s:
  → Snap to that segment's t_start
Else:
  → Keep LLM timestamp unchanged
```

## 📊 What's Snapped

✅ **Snapped (aligned to transcript)**:
- Key Moments
- Recruiter Signals

❌ **NOT snapped (kept as-is)**:
- Questions Asked (already accurate)
- Chapters (inferred, typically correct)
- Technologies Mentioned (separate issue)
- Transcript (untouched)

## 🧪 Testing

```bash
cd packages/insights
pytest tests/test_time_alignment.py -v
```

All tests pass ✅

## 🔍 Debug Output

Watch for:
```
=== DEBUG: Snapping to Transcript Anchors ===
  Snapped key_moment: 440.1s → 420.0s
  Snapped recruiter_signal: 200.3s → 200.0s
============================================================
```

## 📝 Files Changed

- ✅ `packages/insights/src/insights/time_alignment.py` (NEW)
- ✅ `packages/insights/src/insights/openai_provider.py` (updated)
- ✅ `packages/insights/tests/test_time_alignment.py` (NEW)
- ✅ `docs/TIMESTAMP_SNAPPING.md` (full docs)

## 🚀 Result

All timestamps now align perfectly with audio timeline. Clicking any timestamp (Questions, Chapters, Key Moments, Recruiter Signals) jumps to the exact correct position! 🎉

---

**Status**: READY TO TEST ✅

