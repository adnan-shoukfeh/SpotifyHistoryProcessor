"""
Content Type Field Processors

Processors for categorizing and classifying content types.
"""

from typing import Any, Dict


def categorize_listen_type(record: Dict[str, Any]) -> Dict[str, Any]:
    """
    Categorize the type of content (music, podcast, audiobook).
    
    Uses field presence to determine content type:
    - episode_name → podcast
    - audiobook_title → audiobook
    - master_metadata_track_name → music
    - Otherwise → unknown
    
    Args:
        record: Record dictionary
        
    Returns:
        Dictionary with content_type field
    """
    if record.get("episode_name"):
        content_type = "podcast"
    elif record.get("audiobook_title"):
        content_type = "audiobook"
    elif record.get("master_metadata_track_name") or record.get("track_name"):
        content_type = "music"
    else:
        content_type = "unknown"

    return {"content_type": content_type}

