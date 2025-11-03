"""
Data Merger

Functions for merging and filtering multiple Spotify data files.
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from .io_utils import load_json_files as _load_json_files


def load_json_files(input_dir: Path | str) -> List[Dict[str, Any]]:
    """
    Load all JSON files from a directory and combine them.
    
    This is a re-export from io_utils for backward compatibility.
    
    Args:
        input_dir: Path to directory containing JSON files
        
    Returns:
        List of all records combined from all JSON files
    """
    return _load_json_files(input_dir)


def filter_by_date_range(
    records: List[Dict[str, Any]], start_year: int = 2020, end_year: int = 2025
) -> List[Dict[str, Any]]:
    """
    Filter records to only include those from the specified year range.

    Args:
        records: List of streaming records
        start_year: Starting year (inclusive)
        end_year: Ending year (inclusive)

    Returns:
        Filtered list of records
    """
    filtered_records = []
    skipped_count = 0

    for record in records:
        try:
            # Parse the timestamp
            ts_str = record.get("ts") or record.get("timestamp", "")

            if not ts_str:
                # No timestamp, include by default
                filtered_records.append(record)
                continue

            # Handle different timestamp formats
            # Format: "2021-12-26T22:05:39Z" or "YYYY-MM-DD HH:MM:SS"
            if "T" in ts_str:
                # ISO format
                ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            else:
                # Space-separated format
                ts = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")

            # Check if year is in range
            if start_year <= ts.year <= end_year:
                filtered_records.append(record)
            else:
                skipped_count += 1

        except (ValueError, AttributeError) as e:
            # If we can't parse the date, include the record but warn
            print(f"   ⚠️  Warning: Could not parse timestamp '{ts_str}': {e}")
            filtered_records.append(record)

    if skipped_count > 0:
        print(
            f"   ℹ️  Filtered out {skipped_count} records outside {start_year}-{end_year} range"
        )

    return filtered_records


def merge_datasets(
    *datasets: List[Dict[str, Any]], remove_duplicates: bool = False
) -> List[Dict[str, Any]]:
    """
    Merge multiple datasets into one.
    
    Args:
        *datasets: Variable number of dataset lists to merge
        remove_duplicates: Whether to remove duplicate records (experimental)
        
    Returns:
        Merged list of records
    """
    merged = []
    
    for dataset in datasets:
        merged.extend(dataset)
    
    if remove_duplicates:
        # Simple deduplication based on string representation
        # This is experimental and may not work for all cases
        seen = set()
        deduplicated = []
        
        for record in merged:
            # Create a hashable representation
            record_str = str(sorted(record.items()))
            if record_str not in seen:
                seen.add(record_str)
                deduplicated.append(record)
        
        duplicates_removed = len(merged) - len(deduplicated)
        if duplicates_removed > 0:
            print(f"   ℹ️  Removed {duplicates_removed} duplicate records")
        
        return deduplicated
    
    return merged


def get_date_range(records: List[Dict[str, Any]]) -> tuple[str, str]:
    """
    Get the date range of records.
    
    Args:
        records: List of records with timestamp fields
        
    Returns:
        Tuple of (earliest_date, latest_date) in YYYY-MM-DD format
        Returns ("N/A", "N/A") if no valid timestamps found
    """
    timestamps = []
    
    for record in records:
        ts_str = record.get("ts") or record.get("timestamp", "")
        if ts_str:
            timestamps.append(ts_str)
    
    if not timestamps:
        return ("N/A", "N/A")
    
    timestamps.sort()
    return (timestamps[0][:10], timestamps[-1][:10])


def get_statistics(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Get basic statistics about a dataset.
    
    Args:
        records: List of records
        
    Returns:
        Dictionary with statistics
    """
    if not records:
        return {
            "total_records": 0,
            "date_range": ("N/A", "N/A"),
            "fields": [],
        }
    
    date_range = get_date_range(records)
    sample_record = records[0]
    
    return {
        "total_records": len(records),
        "date_range": date_range,
        "fields": list(sample_record.keys()) if sample_record else [],
        "field_count": len(sample_record) if sample_record else 0,
    }

