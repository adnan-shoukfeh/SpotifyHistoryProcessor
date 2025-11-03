"""
I/O Utilities

Shared functions for loading and saving data in various formats.
"""

import json
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd


def load_json(input_file: Path | str) -> List[Dict[str, Any]]:
    """
    Load JSON file and return list of records.
    
    Args:
        input_file: Path to JSON file
        
    Returns:
        List of record dictionaries
        
    Raises:
        FileNotFoundError: If file doesn't exist
        json.JSONDecodeError: If file isn't valid JSON
    """
    input_file = Path(input_file)
    
    if not input_file.exists():
        raise FileNotFoundError(f"File not found: {input_file}")
    
    print(f"📥 Loading: {input_file}")
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Handle both list and single object
    if isinstance(data, dict):
        data = [data]

    print(f"   ✓ Loaded {len(data)} records")
    return data


def save_json(records: List[Dict[str, Any]], output_file: Path | str) -> None:
    """
    Save records to JSON file.
    
    Args:
        records: List of record dictionaries
        output_file: Path to output JSON file
    """
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved JSON: {output_file} ({len(records)} records)")


def save_csv(records: List[Dict[str, Any]], output_file: Path | str) -> None:
    """
    Save records to CSV file using pandas.
    
    Args:
        records: List of record dictionaries
        output_file: Path to output CSV file
    """
    if not records:
        print("⚠️  No records to save")
        return

    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert to DataFrame
    df = pd.DataFrame(records)
    
    # Sort by timestamp if available
    if "ts" in df.columns:
        df = df.sort_values("ts")
    elif "timestamp" in df.columns:
        df = df.sort_values("timestamp")

    # Save to CSV
    df.to_csv(output_file, index=False, encoding="utf-8")
    print(f"✅ Saved CSV: {output_file} ({len(df)} records, {len(df.columns)} columns)")


def load_json_files(input_dir: Path | str) -> List[Dict[str, Any]]:
    """
    Load all JSON files from a directory and combine them.
    
    Args:
        input_dir: Path to directory containing JSON files
        
    Returns:
        List of all records combined from all JSON files
    """
    input_dir = Path(input_dir)
    all_records = []
    json_files = sorted(input_dir.glob("*.json"))
    
    if not json_files:
        print(f"⚠️  No JSON files found in {input_dir}")
        return all_records
    
    print(f"📁 Found {len(json_files)} JSON file(s)")
    
    for json_file in json_files:
        print(f"   Loading: {json_file.name}")
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                
                # Handle both list and single object formats
                if isinstance(data, list):
                    all_records.extend(data)
                else:
                    all_records.append(data)
                    
            print(f"   ✓ Loaded {len(data) if isinstance(data, list) else 1} records")
        except json.JSONDecodeError as e:
            print(f"   ✗ Error reading {json_file.name}: {e}")
        except Exception as e:
            print(f"   ✗ Unexpected error with {json_file.name}: {e}")
    
    return all_records

