"""
Duration Field Processors

Processors for converting and transforming duration-related fields.
"""

from typing import Any, Dict


def convert_duration(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert milliseconds to more readable formats.
    
    Looks for 'ms_played' or 'duration_ms' field and converts to:
    - duration_seconds
    - duration_minutes
    
    Args:
        record: Record dictionary
        
    Returns:
        Dictionary with converted duration fields
    """
    ms = record.get("ms_played") or record.get("duration_ms", 0)
    
    if not ms:
        return {}
    
    try:
        ms = int(ms)
        return {
            "duration_seconds": round(ms / 1000, 2),
            "duration_minutes": round(ms / 60000, 2),
        }
    except (ValueError, TypeError):
        return {}

