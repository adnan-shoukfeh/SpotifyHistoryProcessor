"""
Skip Behavior Field Processors

Processors for analyzing skip and completion behaviors.
"""

from typing import Any, Dict


def flag_skip_behavior(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create flags for different skip behaviors.
    
    Analyzes reason_start and reason_end fields to determine:
    - skipped_forward: Track was skipped forward
    - skipped_back: User went back to previous track
    - completed_track: Track played to completion
    
    Args:
        record: Record dictionary
        
    Returns:
        Dictionary with skip behavior flags
    """
    reason_end = record.get("reason_end", "")
    reason_start = record.get("reason_start", "")
    skipped = record.get("skipped", False)

    return {
        "skipped_forward": skipped and "fwdbtn" in reason_end,
        "skipped_back": "backbtn" in reason_start,
        "completed_track": reason_end == "trackdone",
    }

