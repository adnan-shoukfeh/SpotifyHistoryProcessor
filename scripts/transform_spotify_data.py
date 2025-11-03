#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "pandas",
#     "requests",  # For API calls
# ]
# ///

"""
Spotify Data Transformer (Legacy Script)

A modular script for transforming Spotify streaming history JSON files.
Supports field renaming, filtering, and extensible data enrichment.

NOTE: This is a legacy script maintained for backward compatibility.
The core logic has been moved to src/ modules.
Consider using the main CLI instead: python main.py transform <input> <output>

Usage:
    uv run transform_spotify_data.py <input.json> <output_basename>

Example:
    uv run transform_spotify_data.py spotify_history.json processed_data
    # Outputs: processed_data.json and processed_data.csv
"""

import sys
from pathlib import Path

# Import from src modules
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.transformer import DataTransformer
from src.io_utils import load_json, save_json, save_csv
from src.processors import (
    FieldProcessor,
    extract_date_components,
    convert_duration,
    categorize_listen_type,
    flag_skip_behavior,
)
from lib.spotify_api import SpotifyAPIEnricher


# =============================================================================
# CONFIGURATION SECTION - Modify these to customize behavior
# =============================================================================

# Field renaming: Maps original field names to new names
FIELD_MAPPINGS = {
    "ts": "timestamp",
    "ms_played": "duration_ms",
    "conn_country": "country",
    "master_metadata_track_name": "track_name",
    "master_metadata_album_artist_name": "artist_name",
    "master_metadata_album_album_name": "album_name",
    "spotify_track_uri": "track_uri",
    "spotify_episode_uri": "episode_uri",
}

# Fields to exclude from output
EXCLUDED_FIELDS = [
    "ip_addr",  # Privacy: exclude IP addresses
    "user_agent_decrypted",  # Not typically needed
    "offline_timestamp",  # Can be redundant
]

# Legacy compatibility - not used anymore
KEEP_NULL_FIELDS = True


# =============================================================================
# LEGACY DEFINITIONS - Now imported from src/
# =============================================================================


# =============================================================================
# LEGACY COMPATIBILITY
# =============================================================================
# All classes and functions below have been moved to src/ modules
# This file now just imports and uses them for backward compatibility


# =============================================================================
# MAIN EXECUTION
# =============================================================================


def main():
        """
        Extract date/time components from timestamp.
        Returns dict with new fields to add to the record.
        """
        try:
            ts_str = record.get("ts", "")
            if "T" in ts_str:
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            else:
                dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")

            return {
                "year": dt.year,
                "month": dt.month,
                "day": dt.day,
                "hour": dt.hour,
                "day_of_week": dt.strftime("%A"),
                "date": dt.strftime("%Y-%m-%d"),
            }
        except (ValueError, AttributeError):
            return {}

    @staticmethod
    def convert_duration(record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert milliseconds to more readable formats.
        Returns dict with new fields to add to the record.
        """
        ms = record.get("ms_played", 0)
        if ms:
            return {
                "duration_seconds": round(ms / 1000, 2),
                "duration_minutes": round(ms / 60000, 2),
            }
        return {}

    @staticmethod
    def calculate_completion(record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate completion percentage (requires track duration from API).
        This is a placeholder - implement after adding track duration lookup.
        """
        # TODO: Implement after adding Spotify API integration
        # track_duration = record.get('track_duration_ms')  # Would need to fetch this
        # ms_played = record.get('ms_played', 0)
        # if track_duration and ms_played:
        #     return {'completion_percentage': round((ms_played / track_duration) * 100, 2)}
        return {}

    @staticmethod
    def categorize_listen_type(record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Categorize the type of content (music, podcast, audiobook).
        """
        if record.get("episode_name"):
            content_type = "podcast"
        elif record.get("audiobook_title"):
            content_type = "audiobook"
        elif record.get("master_metadata_track_name"):
            content_type = "music"
        else:
            content_type = "unknown"

        return {"content_type": content_type}

    @staticmethod
    def flag_skip_behavior(record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create flags for different skip behaviors.
        """
        reason_end = record.get("reason_end", "")
        skipped = record.get("skipped", False)

        return {
            "skipped_forward": skipped and "fwdbtn" in reason_end,
            "skipped_back": "backbtn" in record.get("reason_start", ""),
            "completed_track": reason_end == "trackdone",
        }


# =============================================================================
# API INTEGRATION SCAFFOLDING
# =============================================================================


class SpotifyAPIEnricher:
    """
    Handles enrichment from Spotify API.
    Requires Spotify API credentials (Client ID & Secret).
    """

    def __init__(
        self, client_id: Optional[str] = None, client_secret: Optional[str] = None
    ):
        """
        Initialize with Spotify API credentials.
        Get credentials from: https://developer.spotify.com/dashboard
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.track_cache = {}  # Cache to avoid repeated API calls

    def authenticate(self):
        """
        Get Spotify API access token.
        """
        # TODO: Implement OAuth authentication
        # import requests
        # auth_url = 'https://accounts.spotify.com/api/token'
        # auth_response = requests.post(auth_url, {
        #     'grant_type': 'client_credentials',
        #     'client_id': self.client_id,
        #     'client_secret': self.client_secret,
        # })
        # self.access_token = auth_response.json()['access_token']
        pass

    def get_track_info(self, track_uri: str) -> Dict[str, Any]:
        """
        Fetch track information from Spotify API.
        Returns genre, audio features, etc.
        """
        if not self.access_token:
            return {}

        # Check cache first
        if track_uri in self.track_cache:
            return self.track_cache[track_uri]

        # TODO: Implement API call
        # import requests
        # track_id = track_uri.split(':')[-1]
        # headers = {'Authorization': f'Bearer {self.access_token}'}
        #
        # # Get track details
        # track_url = f'https://api.spotify.com/v1/tracks/{track_id}'
        # track_response = requests.get(track_url, headers=headers)
        # track_data = track_response.json()
        #
        # # Get audio features
        # features_url = f'https://api.spotify.com/v1/audio-features/{track_id}'
        # features_response = requests.get(features_url, headers=headers)
        # features_data = features_response.json()
        #
        # result = {
        #     'track_duration_ms': track_data.get('duration_ms'),
        #     'track_popularity': track_data.get('popularity'),
        #     'genres': ','.join(track_data.get('artists', [{}])[0].get('genres', [])),
        #     'danceability': features_data.get('danceability'),
        #     'energy': features_data.get('energy'),
        #     'valence': features_data.get('valence'),
        #     'tempo': features_data.get('tempo'),
        # }
        #
        # self.track_cache[track_uri] = result
        # return result

        return {}

    def enrich_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add Spotify API data to a record.
        """
        track_uri = record.get("spotify_track_uri")
        if track_uri:
            return self.get_track_info(track_uri)
        return {}


# =============================================================================
# TRANSFORMATION PIPELINE
# =============================================================================


class DataTransformer:
    """
    Main transformation pipeline that orchestrates all processing.
    """

    def __init__(
        self,
        field_mappings: Dict[str, str] = None,
        excluded_fields: List[str] = None,
        processors: List[Callable] = None,
        api_enricher: Optional[SpotifyAPIEnricher] = None,
    ):
        """
        Initialize the transformer with configuration.

        Args:
            field_mappings: Dictionary mapping old field names to new names
            excluded_fields: List of field names to exclude
            processors: List of processor functions to apply
            api_enricher: Optional API enricher instance
        """
        self.field_mappings = field_mappings or {}
        self.excluded_fields = set(excluded_fields or [])
        self.processors = processors or []
        self.api_enricher = api_enricher

    def transform_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform a single record through the pipeline.

        1. Apply field processors (add new fields)
        2. Apply API enrichment (if configured)
        3. Rename fields
        4. Remove excluded fields

        Args:
            record: Original record dictionary

        Returns:
            Transformed record dictionary
        """
        # Start with a copy of the original record
        transformed = record.copy()

        # Step 1: Apply all field processors
        for processor in self.processors:
            try:
                new_fields = processor(record)
                transformed.update(new_fields)
            except Exception as e:
                print(f"Warning: Processor {processor.__name__} failed: {e}")

        # Step 2: Apply API enrichment if available
        if self.api_enricher:
            try:
                enriched_fields = self.api_enricher.enrich_record(record)
                transformed.update(enriched_fields)
            except Exception as e:
                print(f"Warning: API enrichment failed: {e}")

        # Step 3: Rename fields according to mappings
        for old_name, new_name in self.field_mappings.items():
            if old_name in transformed:
                transformed[new_name] = transformed.pop(old_name)

        # Step 4: Remove excluded fields
        for field in self.excluded_fields:
            transformed.pop(field, None)

        return transformed

    def transform_dataset(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Transform an entire dataset.

        Args:
            records: List of record dictionaries

        Returns:
            List of transformed records
        """
        transformed_records = []
        total = len(records)

        for i, record in enumerate(records, 1):
            if i % 1000 == 0:
                print(f"  Processing record {i}/{total}...")

            transformed = self.transform_record(record)
            transformed_records.append(transformed)

        return transformed_records


# =============================================================================
# I/O FUNCTIONS
# =============================================================================


def load_json(input_file: Path) -> List[Dict[str, Any]]:
    """Load JSON file."""
    print(f"📥 Loading: {input_file}")
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Handle both list and single object
    if isinstance(data, dict):
        data = [data]

    print(f"   ✓ Loaded {len(data)} records")
    return data


def save_json(records: List[Dict[str, Any]], output_file: Path) -> None:
    """Save records to JSON file."""
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved JSON: {output_file}")


def save_csv(records: List[Dict[str, Any]], output_file: Path) -> None:
    """Save records to CSV file."""
    if not records:
        print("⚠️  No records to save")
        return

    df = pd.DataFrame(records)
    df.to_csv(output_file, index=False, encoding="utf-8")
    print(f"✅ Saved CSV: {output_file}")


# =============================================================================
# MAIN EXECUTION
# =============================================================================


def main():
    """Main execution function."""
    print("🎵 Spotify Data Transformer\n")

    # Parse command line arguments
    if len(sys.argv) != 3:
        print("Usage: uv run transform_spotify_data.py <input.json> <output_basename>")
        print("\nExample:")
        print("  uv run transform_spotify_data.py spotify_history.json processed_data")
        print("  # Creates: processed_data.json and processed_data.csv")
        sys.exit(1)

    input_file = Path(sys.argv[1])
    output_basename = sys.argv[2]

    # Validate input
    if not input_file.exists():
        print(f"❌ Error: Input file '{input_file}' does not exist")
        sys.exit(1)

    # Load data
    records = load_json(input_file)

    # Configure processors
    # Add or remove processors here to customize behavior
    processors = [
        extract_date_components,
        convert_duration,
        categorize_listen_type,
        flag_skip_behavior,
    ]

    # Initialize API enricher (if needed)
    # Uncomment and add credentials to use:
    # api_enricher = SpotifyAPIEnricher(
    #     client_id='YOUR_CLIENT_ID',
    #     client_secret='YOUR_CLIENT_SECRET'
    # )
    # api_enricher.authenticate()
    api_enricher = None

    # Create transformer
    transformer = DataTransformer(
        field_mappings=FIELD_MAPPINGS,
        excluded_fields=EXCLUDED_FIELDS,
        processors=processors,
        api_enricher=api_enricher,
    )

    # Transform data
    print(f"\n⚙️  Transforming {len(records)} records...")
    transformed_records = transformer.transform_dataset(records)

    # Save outputs
    print("\n💾 Saving outputs...")
    output_json = Path(f"{output_basename}.json")
    output_csv = Path(f"{output_basename}.csv")

    save_json(transformed_records, output_json)
    save_csv(transformed_records, output_csv)

    # Print summary
    if transformed_records:
        sample_record = transformed_records[0]
        print("\n📊 Summary:")
        print(f"   • Total records: {len(transformed_records):,}")
        print(f"   • Fields in output: {len(sample_record)}")
        print("   • Output files:")
        print(f"     - {output_json}")
        print(f"     - {output_csv}")

        print("\n🔍 Sample fields in output:")
        for i, key in enumerate(list(sample_record.keys())[:10], 1):
            print(f"     {i}. {key}")
        if len(sample_record) > 10:
            print(f"     ... and {len(sample_record) - 10} more")


if __name__ == "__main__":
    main()


# =============================================================================
# USAGE EXAMPLES & EXTENSION GUIDE
# =============================================================================

"""
HOW TO EXTEND THIS SCRIPT:

1. RENAME FIELDS:
   Simply add entries to FIELD_MAPPINGS dictionary at the top.
   
   Example:
   FIELD_MAPPINGS = {
       "ts": "timestamp",
       "ms_played": "duration_ms",
   }

2. EXCLUDE FIELDS:
   Add field names to EXCLUDED_FIELDS list.
   
   Example:
   EXCLUDED_FIELDS = [
       "ip_addr",
       "offline_timestamp",
   ]

3. ADD SIMPLE PROCESSING:
   Create a new static method in FieldProcessor class.
   
   Example:
   @staticmethod
   def extract_hour(record: Dict[str, Any]) -> Dict[str, Any]:
       ts = record.get('ts', '')
       hour = datetime.fromisoformat(ts.replace('Z', '')).hour
       return {'hour_of_day': hour}
   
   Then add it to the processors list in main():
   processors = [
       FieldProcessor.extract_hour,
       ...
   ]

4. ADD API INTEGRATION:
   Implement methods in SpotifyAPIEnricher class.
   
   Steps:
   a) Get Spotify API credentials from https://developer.spotify.com/dashboard
   b) Implement authenticate() method
   c) Implement get_track_info() method
   d) Initialize in main() with credentials
   e) Pass to DataTransformer

5. ADD CUSTOM ENRICHER:
   Create a new class similar to SpotifyAPIEnricher.
   
   Example for Last.fm integration:
   class LastFmEnricher:
       def __init__(self, api_key):
           self.api_key = api_key
       
       def get_genres(self, artist_name, track_name):
           # Call Last.fm API
           pass
       
       def enrich_record(self, record):
           artist = record.get('master_metadata_album_artist_name')
           track = record.get('master_metadata_track_name')
           return {'genres': self.get_genres(artist, track)}

6. BATCH PROCESSING:
   For large datasets, consider processing in chunks:
   
   def process_in_chunks(records, chunk_size=1000):
       for i in range(0, len(records), chunk_size):
           chunk = records[i:i+chunk_size]
           yield transformer.transform_dataset(chunk)

COMMON USE CASES:

- Add genre tags → Use SpotifyAPIEnricher or LastFmEnricher
- Calculate listening streaks → Add processor that checks consecutive plays
- Identify "discovery" tracks → Add processor checking first play date
- Categorize by time of day → Use extract_date_components processor (already included)
- Flag favorite artists → Add processor that counts plays per artist
"""
