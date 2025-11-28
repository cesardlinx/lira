# Technology Alignment - Fixing Hallucinated Mentions

## Problem Statement

The **Technologies Mentioned** section had two critical issues:

###

 Issue 1: Hallucinated Mentions
- LLM would return timestamps for technologies that were **never actually mentioned** in the transcript
- Example: Vue.js showing timestamps `[440.0, 1198.4]` when only mentioned once at ~1193s

### Issue 2: Inaccurate Timestamps
- Even for real mentions, timestamps were slightly off
- Example: Technology mentioned at 1193s, but LLM returns 1198.4s

### Root Cause
The LLM was generating technology lists and timestamps from **memory/inference** rather than strictly from the transcript text. This led to:
- Invented mentions at random times
- Approximate timestamps based on context rather than actual words

---

## Solution: Transcript-Based Ground Truth

### Core Principle
**Use the transcript as the single source of truth for technology mentions.**

1. Search the transcript text for each technology name
2. Find ALL real occurrences with precise timestamps
3. Use word-level timings (from Deepgram) when available
4. Replace LLM timestamps with canonical transcript-based ones
5. Drop technologies with zero transcript matches (hallucinations)

---

## Implementation

### 1. Technology Detection (`tech_alignment.py`)

#### Fuzzy Matching
```python
_normalize("Vue.js") → "vue.js"
_create_search_patterns("Vue.js") → ["vue.js", "vuejs", "vue"]
```

Handles variations:
- Case insensitive: `"Python"` matches `"python"`, `"PYTHON"`, `"Python"`
- `.js` variants: `"Vue.js"` matches `"Vue.js"`, `"VueJS"`, `"Vue"`
- Abbreviations: `"JavaScript"` matches `"JavaScript"` and `"JS"`

#### Occurrence Finding
```python
find_tech_occurrences_in_transcript("Python", transcript)
→ [(100.0, 0), (200.0, 1), (500.0, 3)]
```

For each real occurrence:
- Returns `(timestamp, segment_index)` tuple
- Uses word-level timing if available (most precise)
- Falls back to segment `t_start` if no word data
- Deduplicates mentions within 5 seconds

### 2. Alignment with LLM Output

```python
align_technologies_with_transcript(insights, transcript)
```

**Process:**
1. For each technology in `insights["technologies"]`:
   - Find all real occurrences in transcript
   - Get canonical timestamps from those occurrences
   - Match LLM timestamps to canonical ones (within 30s tolerance)
   - Replace with canonical timestamps
   - Drop if no transcript match (hallucination)

### 3. Integration Pipeline

```
LLM returns insights
  ↓
normalize_timestamp() → numeric seconds
  ↓
snap_insights_to_transcript() → align key_moments & signals
  ↓
align_technologies_with_transcript() → fix tech mentions ← NEW!
  ↓
Return final insights
```

**Code location:** `packages/insights/src/insights/openai_provider.py`

```python
# After time snapping
insights = align_technologies_with_transcript(
    insights,
    transcript,
    max_time_drift=30.0,      # Match tolerance
    drop_hallucinations=True,  # Remove unmatched techs
)
```

---

## Examples

### Example 1: Hallucinated Mention Removed

**LLM Output:**
```json
{
  "technologies": [
    {
      "name": "Vue.js",
      "timestamps": [440.0, 1198.4],
      "snippet": "..."
    }
  ]
}
```

**Transcript:**
```
[1193.0s @ 19:53] Speaker A: I've worked with Vue.js on several projects
```

**After Alignment:**
```json
{
  "technologies": [
    {
      "name": "Vue.js",
      "timestamps": [1193.0],  // Only real occurrence, corrected timestamp
      "snippet": "..."
    }
  ]
}
```

Changes:
- ✅ Removed hallucinated timestamp (440.0)
- ✅ Corrected real timestamp (1198.4 → 1193.0)

### Example 2: Fully Hallucinated Technology Dropped

**LLM Output:**
```json
{
  "technologies": [
    {"name": "Rust", "timestamps": [500.0], "snippet": "..."}
  ]
}
```

**Transcript:**
```
[No mention of "Rust" anywhere]
```

**After Alignment:**
```json
{
  "technologies": []  // Rust dropped (hallucination)
}
```

### Example 3: Multiple Real Occurrences

**LLM Output:**
```json
{
  "technologies": [
    {"name": "Python", "timestamps": [105.0], "snippet": "..."}
  ]
}
```

**Transcript:**
```
[100.0s] Speaker A: I use Python for backend
[200.0s] Speaker A: Python is great for data science
[300.0s] Speaker B: Do you prefer Python 3?
```

**After Alignment:**
```json
{
  "technologies": [
    {
      "name": "Python",
      "timestamps": [100.0, 200.0, 300.0],  // All real occurrences
      "snippet": "..."
    }
  ]
}
```

### Example 4: Word-Level Precision

**Transcript with Word Timings:**
```
Segment: [100.0s - 110.0s] "I really love Python for backend development"
Words:
  - [100.0s] "I"
  - [100.6s] "really"
  - [101.3s] "love"
  - [101.9s] "Python"  ← Precise timestamp!
  - [102.6s] "for"
  - ...
```

**Result:**
```json
{
  "timestamps": [101.9]  // Word-level precision, not segment start (100.0)
}
```

---

## Configuration

### Parameters

```python
align_technologies_with_transcript(
    insights,
    transcript,
    max_time_drift=30.0,      # How far LLM can be from real occurrence
    drop_hallucinations=True,  # Drop techs with no transcript match
)
```

#### `max_time_drift` (default: 30.0 seconds)
- Maximum distance between LLM timestamp and real occurrence to consider them "the same"
- If LLM returns 1198.4 and real occurrence is at 1193.0, distance = 5.4s → matched
- If LLM returns 440.0 and real occurrence is at 1193.0, distance = 753s → NOT matched

**Tuning:**
- Increase (e.g., 60.0) for longer interviews with sparse mentions
- Decrease (e.g., 15.0) for stricter matching

#### `drop_hallucinations` (default: True)
- If `True`: Technologies with no transcript match are removed
- If `False`: Technologies are kept even if not found (for debugging)

**Recommendation:** Keep at `True` in production to avoid showing false information.

---

## Debug Output

When processing, you'll see:

```
=== DEBUG: Aligning Technologies with Transcript ===
  ✓ Python: [440.0, 1198.4] → [1193.0] (1 real occurrences)
  ❌ Rust: No transcript match (dropped)
  ✓ JavaScript: [100.5, 200.3, 305.0] → [100.0, 200.0, 305.0] (3 real occurrences)
============================================================
```

**Symbols:**
- `✓` Technology found in transcript, timestamps aligned
- `❌` Technology NOT found, dropped (hallucination)
- `⚠️` Technology NOT found, kept anyway (drop_hallucinations=False)

---

## Testing

### Run Tests

```bash
cd packages/insights
pytest tests/test_tech_alignment.py -v
```

### Test Coverage

- ✅ Normalization and fuzzy matching
- ✅ Search pattern generation (.js variants, abbreviations)
- ✅ Finding single and multiple occurrences
- ✅ Word-level timing precision
- ✅ Deduplication within 5 seconds
- ✅ Alignment with LLM timestamps
- ✅ Hallucination detection and removal
- ✅ Edge cases (empty transcript, missing fields, etc.)
- ✅ Real-world Vue.js bug scenario

---

## Technical Details

### Fuzzy Matching Algorithm

1. **Normalization** (`_normalize`)
   - Lowercase
   - Strip whitespace
   - Collapse multiple spaces
   - Remove accents/diacritics

2. **Pattern Generation** (`_create_search_patterns`)
   - Base pattern: normalized tech name
   - `.js` variants: `"vue.js"` → `["vue.js", "vuejs", "vue"]`
   - Common abbreviations: `"javascript"` → `["javascript", "js"]`

3. **Search** (`find_tech_occurrences_in_transcript`)
   - Check each segment's text for pattern matches
   - If match, extract timestamp:
     - Prefer word-level timing (most accurate)
     - Fall back to segment `t_start`
   - Deduplicate occurrences within 5 seconds

### Deduplication Strategy

**Purpose:** Avoid showing multiple timestamps for the same continuous mention.

Occurrences within 5 seconds are considered the same mention and are deduplicated, keeping only the first occurrence.

#### Algorithm

```python
# Sort by timestamp, then remove duplicates within 5 seconds
occurrences.sort(key=lambda x: x[0])
deduplicated = []

for t, idx in occurrences:
    # Only add if not too close to previous occurrence
    if not deduplicated or (t - deduplicated[-1][0]) > 5.0:
        deduplicated.append((t, idx))
```

#### Example

**Before deduplication:**
```python
occurrences = [
    (100.0, 0),  # Python at 100s in segment 0
    (102.0, 1),  # Python at 102s in segment 1 (2s later)
    (104.5, 2),  # Python at 104.5s in segment 2 (4.5s later)
    (200.0, 5),  # Python at 200s in segment 5 (95.5s later)
]
```

**After deduplication:**
```python
deduplicated = [
    (100.0, 0),  # Keep first
    (200.0, 5),  # Keep (>5s from previous)
]
# 102.0 and 104.5 removed (within 5s of 100.0)
```

#### Why Is This Needed?

**Problem 1: Diarization Artifacts**

Deepgram's speaker diarization can split continuous speech into multiple segments:
```
Segment 0: [100.0 - 102.5] Speaker A: "I use Python"
Segment 1: [102.5 - 105.0] Speaker A: "Python for backend"
```
Without deduplication → TWO timestamps (100.0, 102.5) for one continuous mention.

**Problem 2: Repeated Words**

Speakers sometimes repeat words quickly:
```
[100.0s] "I use Python, Python is great for..."
```
We might find "Python" twice in the same segment → still conceptually one mention.

**Problem 3: Overlapping Segments**

Segments can overlap due to interruptions or ASR artifacts:
```
Segment A: [100.0 - 110.0] "...with Python..."
Segment B: [108.0 - 115.0] "Python is great..." (overlaps!)
```

#### Real-World Example

**Transcript:**
```
[100.0s] Speaker A: "I've worked with Python"
[102.0s] Speaker A: "Python is my main language"
[105.0s] Speaker B: "Oh, Python is great!"
[200.0s] Speaker A: "For this project, I used Python"
[550.0s] Speaker B: "Have you tried Python 3.11?"
```

**Without deduplication:**
```json
{"timestamps": [100.0, 102.0, 105.0, 200.0, 550.0]}
```
Shows 5 timestamps (cluttered, first 3 are same discussion).

**With deduplication (5s window):**
```json
{"timestamps": [100.0, 200.0, 550.0]}
```
Shows 3 distinct mentions:
1. **100s**: Initial Python discussion (absorbs 102s and 105s)
2. **200s**: Project discussion
3. **550s**: Python 3.11 discussion

#### The 5-Second Window

**Why 5 seconds?**
- Typical speech patterns: single topic/mention spans 2-5 seconds
- Diarization segments: usually 2-10 seconds long
- User experience: timestamps 2 seconds apart would be confusing

**Tuning the window:**
- **Increase to 10.0**: If getting too many timestamps for same mention
- **Decrease to 2.0**: If missing legitimate separate mentions

Prevents multiple timestamps for:
- Speaker interruptions
- Diarization artifacts
- Repeated words in quick succession

---

## Limitations & Future Improvements

### Current Limitations

1. **Acronym Handling**
   - Only handles common ones (JS for JavaScript)
   - May miss: ML (Machine Learning), AI (Artificial Intelligence)

2. **Compound Names**
   - "React Native" might only match "React"
   - "Spring Boot" might only match "Spring"

3. **Context-Dependent Names**
   - "Python" might match "python" the snake in non-technical context
   - Could use surrounding context for validation

4. **Word Timing Availability**
   - Depends on Deepgram API response including word-level data
   - Falls back to segment timing if unavailable

### Future Improvements

1. **Smarter Context Validation**
   ```python
   # Check surrounding words for technical context
   if "python" in text:
       context_words = get_surrounding_words(text, "python", n=5)
       if is_technical_context(context_words):
           # This is the programming language
   ```

2. **Acronym Dictionary**
   ```python
   TECH_ACRONYMS = {
       "ML": "Machine Learning",
       "AI": "Artificial Intelligence",
       "DB": "Database",
       # ...
   }
   ```

3. **Compound Name Handling**
   ```python
   # Match "React Native" as a unit before trying "React"
   patterns = ["react native", "react"]
   ```

4. **Confidence Scoring**
   ```python
   # Return confidence with each occurrence
   (timestamp, segment_idx, confidence_score)
   ```

---

## Acceptance Criteria

After this fix:

✅ Technologies section shows only REAL mentions from transcript  
✅ Timestamps are accurate (transcript-based, not LLM guesses)  
✅ Word-level timing used when available (most precise)  
✅ Hallucinated technologies are removed  
✅ Multiple occurrences of same tech are all captured  
✅ Clicking technology timestamps jumps to correct audio position  
✅ No regression to other sections (Questions, Chapters, Key Moments, Signals)  
✅ Works for both English and Spanish interviews  
✅ Handles variations (Vue.js, VueJS, Vue all match)  

---

## Troubleshooting

### Technology Still Showing Wrong Timestamps?

1. **Check debug logs** (backend terminal):
   ```
   ✓ Python: [440.0] → [1193.0] (1 real occurrences)
   ```
   If you don't see this, alignment didn't occur.

2. **Verify transcript has the technology**:
   - Search the transcript text manually
   - Check spelling/capitalization

3. **Check pattern matching**:
   ```python
   from insights.tech_alignment import _create_search_patterns
   patterns = _create_search_patterns("Your Tech")
   print(patterns)  # Does this match what's in transcript?
   ```

### Technology Incorrectly Dropped?

1. **Check transcript text**:
   - Is the tech actually mentioned?
   - Could be a synonym (e.g., "JS" vs "JavaScript")

2. **Add pattern variant**:
   - Edit `_create_search_patterns()` to handle new variant

3. **Temporarily disable dropping**:
   ```python
   align_technologies_with_transcript(..., drop_hallucinations=False)
   ```

### Too Many Occurrences Returned?

1. **Check deduplication window** (currently 5 seconds):
   - May need to increase for repeated mentions

2. **False positives** (e.g., "python" the snake):
   - Consider adding context validation (future improvement)

---

## Related Documentation

- **`docs/TIMESTAMP_BUG_ROOT_CAUSE.md`** - Original absolute timestamp fix
- **`docs/TIMESTAMP_SNAPPING.md`** - Time alignment for Key Moments/Signals
- **`packages/insights/src/insights/tech_alignment.py`** - Source code
- **`packages/insights/tests/test_tech_alignment.py`** - Test suite

---

## Summary

**Problem**: Technologies section showed hallucinated mentions and inaccurate timestamps.

**Solution**: Use transcript as ground truth, search for real occurrences, use word-level timings for precision, drop hallucinations.

**Result**: Technologies section now shows ONLY real mentions with accurate, clickable timestamps! 🎯

