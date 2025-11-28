# Debug Logging Guide - Timestamp Bug Investigation

## Overview

Comprehensive debug logging has been added throughout the LIRA pipeline to help diagnose timestamp issues. The logs trace timestamp values from Deepgram → LLM → Backend Normalization → API Response → Frontend Display.

---

## 🔍 What's Being Logged

### Backend Logs (Python - Terminal/Console)

#### 1. **Transcript from Deepgram** (`apps/api/pipeline.py`)
```
=== DEBUG: Transcript from Deepgram ===
Total segments: 145
First segment t_start: 0.5 (type: <class 'float'>)
Last segment t_start: 1832.4 (type: <class 'float'>)
============================================================
```

**What to check:**
- ✅ t_start values should be `float` type
- ✅ Values should be reasonable (seconds from start)

#### 2. **Raw LLM Response** (`packages/insights/src/insights/openai_provider.py`)
```
=== DEBUG: Raw LLM Response (before normalization) ===
Sample question t_start (raw): 16:10 (type: <class 'str'>)
Sample chapter t_start (raw): 0.0 (type: <class 'float'>)
```

**What to check:**
- ⚠️ If type is `str` (like "16:10"), normalization is needed
- ✅ If type is `float`, it's already correct
- 🐛 If type is `str` and shows "16:10", this is the bug!

#### 3. **After Normalization** (`packages/insights/src/insights/openai_provider.py`)
```
  Question 0: '16:10' (<class 'str'>) -> 970.0 (float)
  Question 1: '5:30' (<class 'str'>) -> 330.0 (float)
  Question 2: 120.5 (<class 'float'>) -> 120.5 (float)

=== DEBUG: After Normalization ===
Sample question t_start (normalized): 970.0 (type: <class 'float'>)
Sample chapter t_start (normalized): 0.0 (type: <class 'float'>)
============================================================
```

**What to check:**
- ✅ All timestamps should now be `float` type
- ✅ String conversions should be correct ("16:10" → 970.0)
- ✅ Already-numeric values should pass through unchanged

#### 4. **Final Insights** (`apps/api/pipeline.py`)
```
=== DEBUG: Final Insights (after analysis) ===
Questions count: 12
First question: 'What is your experience with Python?'
First question t_start: 970.0 (type: <class 'float'>)
Chapters count: 4
First chapter: 'Introduction'
First chapter t_start: 0.0 (type: <class 'float'>)
============================================================
```

**What to check:**
- ✅ All timestamps should be `float`
- ✅ Values should match the normalized values above

---

### Frontend Logs (JavaScript - Browser Console)

#### 5. **API Response** (`apps/web/src/App.tsx`)
```
=== DEBUG: API Response - Insights Received ===
Full insights object: {summary: {...}, questions: Array(12), chapters: Array(4), ...}
First question from API: {question: "What is your experience?", t_start: 970}
First question t_start: 970 type: number
First chapter from API: {title: "Introduction", t_start: 0, t_end: 330}
First chapter t_start: 0 type: number
=====================================
```

**What to check:**
- ✅ `t_start` should be type `number` (not string)
- ✅ Values should match backend output (970.0 in Python = 970 in JS)
- 🐛 If type is `string`, the API serialization is broken!

#### 6. **Questions Section Component** (`apps/web/src/components/insights/QuestionsSection.tsx`)
```
=== DEBUG: Questions Section ===
Total questions: 12
First question: {question: "What is your experience?", t_start: 970}
First question t_start: 970 type: number
Formatted as: 16:10
=====================================
```

**What to check:**
- ✅ `t_start` should be type `number`
- ✅ Formatted output should be correct ("970 → 16:10")
- 🐛 If "Formatted as: 00:16", the `formatTime()` function is broken!

#### 7. **Chapters Section Component** (`apps/web/src/components/insights/ChaptersSection.tsx`)
```
=== DEBUG: Chapters Section ===
Total chapters: 4
First chapter: {title: "Introduction", t_start: 0, t_end: 330}
First chapter t_start: 0 type: number
Formatted as: 00:00 - 05:30
=====================================
```

#### 8. **Technologies Section Component** (`apps/web/src/components/insights/TechnologiesSection.tsx`)
```
=== DEBUG: Technologies Section ===
Total technologies: 8
First tech: {name: "Python", timestamps: Array(3), snippet: "..."}
First tech timestamp: 135 type: number
Formatted as: 02:15
=====================================
```

#### 9. **Format Time Function** (`apps/web/src/utils/timeFormatter.ts`)
```
formatTime input: 970 (type: number)
formatTime output: 16:10 (from 970s)
```

**What to check:**
- ✅ Input should be type `number`
- ✅ Output should be correct formatted string
- ⚠️ Warning messages indicate invalid input

#### 10. **Seeking** (When clicking timestamps)
```
DEBUG: Seeking to 970 seconds
DEBUG: Seeking to chapter Introduction at 0 seconds
DEBUG: Seeking to Python at 135 seconds
```

**What to check:**
- ✅ Seek values should be numeric seconds (not formatted strings)

---

## 🔧 How to Use These Logs

### Step 1: Upload an Audio File
1. Start backend: `cd apps/api && uvicorn main:app --reload`
2. Start frontend: `cd apps/web && npm run dev`
3. Upload an interview audio file

### Step 2: Watch Backend Terminal
Look for the debug output blocks in order:
1. ✅ Transcript from Deepgram (should show numeric seconds)
2. ⚠️ Raw LLM Response (may show strings like "16:10")
3. ✅ After Normalization (should convert to 970.0)
4. ✅ Final Insights (should be all floats)

### Step 3: Watch Browser Console
1. Open DevTools → Console tab
2. Look for debug output when insights load:
   - API Response (should show type: number)
   - Each section's component logs (should show numeric values)
   - formatTime logs (should show correct conversions)

### Step 4: Identify the Problem

**If timestamps are wrong, trace backwards:**

#### Problem: "16:10" displays as "00:16"

**Check 1: Frontend formatTime**
```
formatTime input: 16 (type: number)  // ❌ Should be 970!
```
→ **Root cause**: API sent wrong value

**Check 2: API Response**
```
First question t_start: 16 type: number  // ❌ Should be 970!
```
→ **Root cause**: Backend normalization failed

**Check 3: After Normalization**
```
Question 0: '16:10' (str) -> 16.0 (float)  // ❌ Should be 970.0!
```
→ **Root cause**: `normalize_timestamp()` function is broken

**Check 4: Raw LLM Response**
```
Sample question t_start (raw): 16:10 (type: str)  // Expected
```
→ **This is OK**: LLM returned string, normalization should fix it

---

## 📊 Expected vs Buggy Output

### ✅ EXPECTED (Correct Behavior)

**Backend Terminal:**
```
=== DEBUG: Raw LLM Response (before normalization) ===
Sample question t_start (raw): 16:10 (type: <class 'str'>)

  Question 0: '16:10' (str) -> 970.0 (float)

=== DEBUG: After Normalization ===
Sample question t_start (normalized): 970.0 (type: <class 'float'>)

=== DEBUG: Final Insights ===
First question t_start: 970.0 (type: <class 'float'>)
```

**Browser Console:**
```
=== DEBUG: API Response ===
First question t_start: 970 type: number

=== DEBUG: Questions Section ===
First question t_start: 970 type: number
Formatted as: 16:10
```

**UI Display:** `[16:10]` ✅

---

### 🐛 BUGGY (If Still Broken)

**Scenario 1: Normalization Failed**
```
Backend:
  Question 0: '16:10' (str) -> 16.0 (float)  // ❌ Wrong!

Browser:
  First question t_start: 16 type: number
  Formatted as: 00:16  // ❌ Wrong!
```

**Scenario 2: API Serialization Issue**
```
Backend:
  First question t_start: 970.0 (type: float)  // ✅ Correct

Browser:
  First question t_start: "970" type: string  // ❌ String!
```

**Scenario 3: Frontend Formatting Bug**
```
Browser:
  First question t_start: 970 type: number  // ✅ Correct
  Formatted as: 00:970  // ❌ Wrong format!
```

---

## 🧹 Removing Debug Logs

Once the bug is fixed, remove debug statements by searching for:

**Backend (Python):**
```bash
grep -r "DEBUG:" apps/api/ packages/insights/
```

**Frontend (TypeScript):**
```bash
grep -r "DEBUG:" apps/web/src/
grep -r "console.log.*DEBUG" apps/web/src/
```

Or just remove the specific blocks marked with "// DEBUG:" or "# DEBUG:".

---

## 📝 Summary

**Debug Checkpoints:**
1. ✅ Deepgram returns numeric seconds
2. ⚠️ LLM may return strings or numbers
3. ✅ Normalization converts all to float
4. ✅ API sends numeric JSON
5. ✅ Frontend receives as number
6. ✅ formatTime converts to display string
7. ✅ Display shows correct "MM:SS"

**If any checkpoint fails, you've found the bug!**

