"""
DateTime Field Processors

Processors for extracting and transforming datetime-related fields.
"""

from datetime import datetime
from typing import Any, Dict


def extract_date_components(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract date/time components from timestamp field.
    
    Looks for 'ts' or 'timestamp' field and extracts:
    - year, month, day, hour
    - day_of_week (e.g., "Monday")
    - date (YYYY-MM-DD format)
    
    Args:
        record: Record dictionary
        
    Returns:
        Dictionary with extracted date components
    """
    try:
        # Try to find timestamp field
        ts_str = record.get("ts") or record.get("timestamp", "")
        
        if not ts_str:
            return {}
        
        # Parse timestamp (handle both ISO and space-separated formats)
        if "T" in ts_str:
            # ISO format: "2021-12-26T22:05:39Z"
            dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        else:
            # Space-separated format: "YYYY-MM-DD HH:MM:SS"
            dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")

        return {
            "year": dt.year,
            "month": dt.month,
            "day": dt.day,
            "hour": dt.hour,
            "day_of_week": dt.strftime("%A"),
            "date": dt.strftime("%Y-%m-%d"),
        }
    except (ValueError, AttributeError) as e:
        # If parsing fails, return empty dict
        return {}

