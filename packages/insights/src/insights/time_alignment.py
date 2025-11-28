"""
Time Alignment Utilities for LIRA Insights

Helps align LLM-extracted timestamps with actual transcript segment boundaries.
"""

from typing import Dict, List


def snap_to_transcript_anchor(
    hinted_time: float,
    transcript: List[Dict],
    tolerance: float = 2.0,
    max_distance: float = 30.0,
) -> float:
    """
    Snap a hinted timestamp to the best transcript segment start time.

    This ensures that timestamps extracted by the LLM align with actual
    transcript segment boundaries, making them clickable and accurate.

    Args:
        hinted_time: The timestamp suggested by the LLM (in seconds)
        transcript: List of transcript segments with t_start, t_end, text
        tolerance: Seconds of tolerance for checking if time is "within" segment
        max_distance: Maximum distance (seconds) to snap; beyond this, no snap

    Returns:
        Snapped timestamp (float in seconds), or original if no good match

    Rules:
        1) If a segment contains the time within [t_start - tolerance, t_end + tolerance]:
           return its t_start (the segment that overlaps the hint).
        2) Else, find the segment whose t_start is closest to hinted_time.
           If |t_start - hinted_time| <= max_distance, return that segment.t_start.
        3) Else, return hinted_time unchanged (LLM hint was too far from any segment).

    Examples:
        >>> transcript = [
        ...     {"t_start": 0.0, "t_end": 10.0, "text": "Hello"},
        ...     {"t_start": 10.5, "t_end": 20.0, "text": "World"},
        ... ]
        >>> snap_to_transcript_anchor(440.1, transcript)  # No match within 30s
        440.1
        >>> snap_to_transcript_anchor(11.0, transcript, tolerance=2.0)
        10.5  # Snaps to second segment
    """
    # Validate inputs
    if not transcript or not isinstance(transcript, list):
        return hinted_time

    if hinted_time < 0:
        return 0.0

    # Rule 1: Check if hinted_time falls within any segment (with tolerance)
    for segment in transcript:
        t_start = segment.get("t_start", 0.0)
        t_end = segment.get("t_end", t_start)

        # Check if hinted_time is within [t_start - tolerance, t_end + tolerance]
        if (t_start - tolerance) <= hinted_time <= (t_end + tolerance):
            # This segment overlaps the hinted time
            return float(t_start)

    # Rule 2: Find the closest segment by t_start
    closest_segment = None
    min_distance = float("inf")

    for segment in transcript:
        t_start = segment.get("t_start", 0.0)
        distance = abs(t_start - hinted_time)

        if distance < min_distance:
            min_distance = distance
            closest_segment = segment

    # If we found a close segment within max_distance, snap to it
    if closest_segment and min_distance <= max_distance:
        return float(closest_segment.get("t_start", hinted_time))

    # Rule 3: No good match, return original hint
    return float(hinted_time)


def snap_insights_to_transcript(
    insights: Dict,
    transcript: List[Dict],
    sections: List[str] = None,
    tolerance: float = 2.0,
    max_distance: float = 30.0,
) -> Dict:
    """
    Snap timestamps in specified insight sections to transcript anchors.

    Args:
        insights: The insights dictionary with various sections
        transcript: The transcript segments to snap to
        sections: List of section names to snap (e.g., ["key_moments", "recruiter_signals"])
                  If None, snaps all known sections
        tolerance: Passed to snap_to_transcript_anchor
        max_distance: Passed to snap_to_transcript_anchor

    Returns:
        Modified insights dictionary with snapped timestamps
    """
    if sections is None:
        sections = ["key_moments", "recruiter_signals"]

    # Snap key_moments
    if "key_moments" in sections and "key_moments" in insights:
        if isinstance(insights["key_moments"], list):
            for moment in insights["key_moments"]:
                if "t_start" in moment:
                    original = moment["t_start"]
                    snapped = snap_to_transcript_anchor(
                        original, transcript, tolerance, max_distance
                    )
                    moment["t_start"] = snapped

    # Snap recruiter_signals
    if "recruiter_signals" in sections and "recruiter_signals" in insights:
        if isinstance(insights["recruiter_signals"], list):
            for signal in insights["recruiter_signals"]:
                if "t_start" in signal:
                    original = signal["t_start"]
                    snapped = snap_to_transcript_anchor(
                        original, transcript, tolerance, max_distance
                    )
                    signal["t_start"] = snapped

    return insights
