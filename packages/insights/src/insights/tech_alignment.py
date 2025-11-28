"""
Technology Mention Alignment for LIRA Insights

Aligns LLM-extracted technology mentions with actual transcript occurrences,
using word-level timings when available to eliminate hallucinations.
"""

import re
import unicodedata
from typing import Dict, List, Tuple


def _normalize(s: str) -> str:
    """
    Normalize a string for fuzzy matching.
    
    - Lowercase
    - Strip whitespace
    - Collapse multiple spaces
    - Remove accents/diacritics
    
    Args:
        s: Input string
        
    Returns:
        Normalized string
        
    Examples:
        >>> _normalize("Vue.js")
        'vue.js'
        >>> _normalize("  Python  3.11  ")
        'python 3.11'
    """
    if not s:
        return ""
    
    # Lowercase and strip
    s = s.lower().strip()
    
    # Collapse whitespace
    s = " ".join(s.split())
    
    # Remove accents (NFD normalization + filter)
    s = "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )
    
    return s


def _create_search_patterns(tech_name: str) -> List[str]:
    """
    Create search patterns for a technology name.
    
    Handles variations like:
    - "Vue.js" → ["vue.js", "vuejs", "vue"]
    - "React.js" → ["react.js", "reactjs", "react"]
    - "Node.js" → ["node.js", "nodejs", "node"]
    - "Python" → ["python"]
    
    Args:
        tech_name: Technology name
        
    Returns:
        List of normalized search patterns
    """
    normalized = _normalize(tech_name)
    patterns = [normalized]
    
    # Handle .js variants
    if ".js" in normalized:
        # "vue.js" → also search for "vuejs"
        without_dot = normalized.replace(".js", "js")
        patterns.append(without_dot)
        
        # Also try just the base name
        base = normalized.replace(".js", "")
        if len(base) > 2:  # Avoid too-short patterns
            patterns.append(base)
    
    # Handle common abbreviations
    # "JavaScript" → also "JS"
    if normalized == "javascript":
        patterns.append("js")
    
    return patterns


def find_tech_occurrences_in_transcript(
    tech_name: str,
    transcript: List[Dict],
) -> List[Tuple[float, int]]:
    """
    Find all canonical occurrences of a technology in the transcript.
    
    Returns a list of (t_start, segment_index) tuples for each real occurrence.
    Uses word-level timings if available, otherwise falls back to segment timing.
    
    Args:
        tech_name: Technology name (e.g., "Vue.js", "Python")
        transcript: List of transcript segments with:
                    - text: str
                    - t_start: float
                    - words: Optional[List[Dict]] with start, end, text
                    
    Returns:
        List of (timestamp, segment_index) tuples, sorted by timestamp
        
    Examples:
        >>> transcript = [
        ...     {"t_start": 100.0, "text": "I use Python", "words": [...]},
        ...     {"t_start": 500.0, "text": "Python is great", "words": [...]}
        ... ]
        >>> find_tech_occurrences_in_transcript("Python", transcript)
        [(100.0, 0), (500.0, 1)]
    """
    occurrences = []
    patterns = _create_search_patterns(tech_name)
    
    for seg_idx, segment in enumerate(transcript):
        text = segment.get("text", "")
        if not text:
            continue
        
        normalized_text = _normalize(text)
        
        # Check if any pattern matches in this segment
        found_in_segment = False
        for pattern in patterns:
            if pattern in normalized_text:
                found_in_segment = True
                break
        
        if not found_in_segment:
            continue
        
        # Found a match! Now determine the best timestamp
        t_start = segment.get("t_start", 0.0)
        
        # Try to use word-level timing for more precision
        words = segment.get("words")
        if words and isinstance(words, list):
            # Find the word(s) that match the technology
            best_word_start = None
            
            for word_info in words:
                word_text = word_info.get("text", "")
                normalized_word = _normalize(word_text)
                
                # Check if this word matches any pattern
                for pattern in patterns:
                    if normalized_word == pattern or pattern in normalized_word:
                        word_start = word_info.get("start")
                        if word_start is not None:
                            best_word_start = word_start
                            break
                
                if best_word_start is not None:
                    break
            
            # Use word timing if found, otherwise segment timing
            if best_word_start is not None:
                t_start = best_word_start
        
        occurrences.append((float(t_start), seg_idx))
    
    # Sort by timestamp and remove duplicates within 5 seconds
    occurrences.sort(key=lambda x: x[0])
    deduplicated = []
    
    for t, idx in occurrences:
        # Only add if not too close to previous occurrence
        if not deduplicated or (t - deduplicated[-1][0]) > 5.0:
            deduplicated.append((t, idx))
    
    return deduplicated


def align_technologies_with_transcript(
    insights: Dict,
    transcript: List[Dict],
    max_time_drift: float = 30.0,
    drop_hallucinations: bool = True,
) -> Dict:
    """
    Align technology mentions with actual transcript occurrences.
    
    For each technology in insights["technologies"]:
    1. Find all real occurrences in the transcript
    2. Match LLM-provided timestamps to real occurrences
    3. Replace timestamps with canonical transcript-based ones
    4. Drop hallucinated mentions (no match in transcript)
    
    Args:
        insights: Insights dictionary with technologies section
        transcript: Transcript segments with text and optional word timings
        max_time_drift: Maximum seconds between LLM timestamp and real occurrence
                        to consider them the same mention (default 30.0)
        drop_hallucinations: If True, drop technologies with no transcript match
        
    Returns:
        Modified insights with aligned technology timestamps
    """
    if "technologies" not in insights:
        return insights
    
    if not isinstance(insights["technologies"], list):
        return insights

    aligned_technologies = []
    
    for tech in insights["technologies"]:
        tech_name = tech.get("name", "")
        if not tech_name:
            continue
        
        # Find all real occurrences in transcript
        real_occurrences = find_tech_occurrences_in_transcript(
            tech_name, transcript
        )

        if not real_occurrences:
            # No real occurrences found
            if not drop_hallucinations:
                # Keep it but mark as potentially hallucinated
                aligned_technologies.append(tech)
            continue
        
        # Extract canonical timestamps from real occurrences
        canonical_timestamps = [t for t, _ in real_occurrences]
        
        # Get LLM-provided timestamps
        llm_timestamps = tech.get("timestamps", [])
        
        # Match LLM timestamps to canonical ones, or just use canonical
        if llm_timestamps:
            # Try to match each LLM timestamp to a canonical one
            matched_canonical = set()
            
            for llm_ts in llm_timestamps:
                # Find closest canonical timestamp
                closest_canonical = min(
                    canonical_timestamps,
                    key=lambda ct: abs(ct - llm_ts)
                )
                
                # If within drift tolerance, match them
                if abs(closest_canonical - llm_ts) <= max_time_drift:
                    matched_canonical.add(closest_canonical)
            
            # Use matched canonical timestamps, or all if none matched
            if matched_canonical:
                final_timestamps = sorted(list(matched_canonical))
            else:
                # No LLM timestamps matched, use all canonical
                final_timestamps = canonical_timestamps
        else:
            # No LLM timestamps, use all canonical
            final_timestamps = canonical_timestamps
        
        # Update the technology entry
        tech["timestamps"] = final_timestamps
        aligned_technologies.append(tech)

    insights["technologies"] = aligned_technologies

    return insights


def extract_snippet_from_transcript(
    tech_name: str,
    timestamp: float,
    transcript: List[Dict],
    context_words: int = 10,
) -> str:
    """
    Extract a snippet from the transcript around a technology mention.
    
    Args:
        tech_name: Technology name
        timestamp: Timestamp where technology is mentioned
        transcript: Transcript segments
        context_words: Number of words to include around the mention
        
    Returns:
        Snippet string with the technology mention in context
    """
    # Find the segment containing this timestamp
    target_segment = None
    for segment in transcript:
        t_start = segment.get("t_start", 0.0)
        t_end = segment.get("t_end", t_start + 10.0)
        
        if t_start <= timestamp <= t_end + 5.0:  # 5s tolerance
            target_segment = segment
            break
    
    if not target_segment:
        return ""
    
    # Return the full segment text as snippet
    text = target_segment.get("text", "")
    
    # Truncate if too long (keep around the tech mention)
    if len(text) > 200:
        normalized_text = _normalize(text)
        patterns = _create_search_patterns(tech_name)
        
        # Find where tech appears in normalized text
        tech_pos = -1
        for pattern in patterns:
            tech_pos = normalized_text.find(pattern)
            if tech_pos >= 0:
                break
        
        if tech_pos >= 0:
            # Extract around the mention
            start = max(0, tech_pos - 100)
            end = min(len(text), tech_pos + 100)
            snippet = text[start:end].strip()
            
            if start > 0:
                snippet = "..." + snippet
            if end < len(text):
                snippet = snippet + "..."
            
            return snippet
    
    return text

