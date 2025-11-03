#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "pandas",
# ]
# ///

"""
Spotify Extended Streaming History Merger (Legacy Script)

This script merges multiple Spotify Extended Streaming History JSON files
into a single JSON file and a CSV file, filtering for records from 2020-2025.

NOTE: This is a legacy script maintained for backward compatibility.
The core logic has been moved to src.merger module.
Consider using the main CLI instead: python main.py merge <input> <output>

Usage:
    uv run merge_spotify_history.py <input_directory> <output_directory>

Example:
    uv run merge_spotify_history.py ./spotify_data ./output
"""

import sys
from pathlib import Path

# Import from src modules
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.merger import load_json_files, filter_by_date_range
from src.io_utils import save_json, save_csv


def save_as_json(records, output_file):
    """Wrapper for backward compatibility."""
    return save_json(records, output_file)


def save_as_csv(records, output_file):
    """Wrapper for backward compatibility."""
    return save_csv(records, output_file)


# Remove old function definitions - they're now in src/
def main():
    """Main function to orchestrate the merging process."""
    print("🎵 Spotify Extended Streaming History Merger\n")
    
    # Parse command line arguments
    if len(sys.argv) != 3:
        print("Usage: uv run merge_spotify_history.py <input_directory> <output_directory>")
        print("\nExample:")
        print("  uv run merge_spotify_history.py ./spotify_data ./output")
        sys.exit(1)
    
    input_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    
    # Validate input directory
    if not input_dir.exists():
        print(f"❌ Error: Input directory '{input_dir}' does not exist")
        sys.exit(1)
    
    if not input_dir.is_dir():
        print(f"❌ Error: '{input_dir}' is not a directory")
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"📂 Input directory: {input_dir}")
    print(f"📂 Output directory: {output_dir}\n")
    
    # Load all JSON files
    print("📥 Loading JSON files...")
    all_records = load_json_files(input_dir)
    
    if not all_records:
        print("❌ No records loaded. Exiting.")
        sys.exit(1)
    
    print(f"\n📊 Total records loaded: {len(all_records)}")
    
    # Filter by date range (2020-2025)
    print("\n🔍 Filtering records (2020-2025)...")
    filtered_records = filter_by_date_range(all_records, 2020, 2025)
    print(f"📊 Records after filtering: {len(filtered_records)}")
    
    # Define output files
    output_json = output_dir / "spotify_streaming_history_combined.json"
    output_csv = output_dir / "spotify_streaming_history_combined.csv"
    
    # Save as JSON
    print("\n💾 Saving combined data...")
    save_as_json(filtered_records, output_json)
    
    # Save as CSV
    save_as_csv(filtered_records, output_csv)
    
    # Print summary
    print("\n" + "="*60)
    print("✨ Merge Complete!")
    print("="*60)
    print(f"📁 Output files:")
    print(f"   • {output_json}")
    print(f"   • {output_csv}")
    print(f"\n📈 Statistics:")
    print(f"   • Total records processed: {len(all_records):,}")
    print(f"   • Records in 2020-2025 range: {len(filtered_records):,}")
    print(f"   • Date range: ", end="")
    
    if filtered_records:
        timestamps = [r.get('ts', '') for r in filtered_records if r.get('ts')]
        if timestamps:
            timestamps.sort()
            print(f"{timestamps[0][:10]} to {timestamps[-1][:10]}")
        else:
            print("N/A")
    else:
        print("N/A")


if __name__ == "__main__":
    main()
