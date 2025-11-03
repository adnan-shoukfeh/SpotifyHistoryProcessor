"""
JSON Inspector

Advanced analysis and inspection of JSON data structures.
"""

import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from .io_utils import load_json


class JSONInspector:
    """
    Analyzes JSON files to understand their structure and suggest transformations.
    
    Provides intelligent field detection, type inference, and transformation suggestions.
    """

    def __init__(self):
        self.analysis_result = None

    def analyze_file(
        self, file_path: Path | str, sample_size: int = 100
    ) -> Dict[str, Any]:
        """
        Analyze JSON file structure with intelligent field detection.

        Args:
            file_path: Path to JSON file
            sample_size: Number of records to analyze (None for all)

        Returns:
            Dictionary containing analysis results
        """
        print(f"🔍 Analyzing: {file_path}\n")

        # Load records
        records = load_json(file_path)

        if not records:
            return {"error": "No records found in file"}

        # Sample records if needed
        if sample_size and len(records) > sample_size:
            import random

            records_to_analyze = random.sample(records, sample_size)
            print(f"   Analyzing {sample_size} of {len(records)} records\n")
        else:
            records_to_analyze = records

        # Perform analysis
        field_analysis = self._analyze_fields(records_to_analyze)
        statistics = self._generate_statistics(records, records_to_analyze)
        suggestions = self._suggest_transformations(field_analysis)

        self.analysis_result = {
            "file": str(file_path),
            "total_records": len(records),
            "analyzed_records": len(records_to_analyze),
            "field_count": len(field_analysis),
            "fields": field_analysis,
            "statistics": statistics,
            "suggestions": suggestions,
        }

        return self.analysis_result

    def _analyze_fields(self, records: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Analyze each field in the records.

        Args:
            records: List of records to analyze

        Returns:
            Dictionary mapping field names to their analysis
        """
        # Collect all field names
        all_fields: Set[str] = set()
        for record in records:
            all_fields.update(record.keys())

        field_analysis = {}

        for field_name in sorted(all_fields):
            # Collect values for this field
            values = [record.get(field_name) for record in records]
            non_null_values = [v for v in values if v is not None]

            analysis = {
                "name": field_name,
                "null_count": len(values) - len(non_null_values),
                "null_percentage": round(
                    (len(values) - len(non_null_values)) / len(values) * 100, 1
                ),
                "sample_values": self._get_sample_values(non_null_values, limit=5),
                "data_type": self._infer_data_type(non_null_values),
                "format": self._detect_format(field_name, non_null_values),
                "meaning": self._suggest_field_meaning(field_name, non_null_values),
                "unique_count": len(set(str(v) for v in non_null_values)),
            }

            # Add type-specific analysis
            if analysis["data_type"] == "numeric":
                analysis["statistics"] = self._numeric_statistics(non_null_values)

            field_analysis[field_name] = analysis

        return field_analysis

    def _get_sample_values(self, values: List[Any], limit: int = 5) -> List[Any]:
        """Get representative sample values."""
        if not values:
            return []

        # Get unique values if possible
        unique_values = list(set(str(v) for v in values))[:limit]

        # Convert back to original type representation
        return unique_values

    def _infer_data_type(self, values: List[Any]) -> str:
        """
        Infer the primary data type of the values.

        Returns:
            One of: "string", "numeric", "boolean", "null", "object", "array", "mixed"
        """
        if not values:
            return "null"

        types = Counter()
        for value in values:
            if value is None:
                types["null"] += 1
            elif isinstance(value, bool):
                types["boolean"] += 1
            elif isinstance(value, (int, float)):
                types["numeric"] += 1
            elif isinstance(value, str):
                types["string"] += 1
            elif isinstance(value, dict):
                types["object"] += 1
            elif isinstance(value, list):
                types["array"] += 1

        # Get most common type
        if len(types) == 1:
            return list(types.keys())[0]
        elif len(types) > 1:
            most_common = types.most_common(1)[0][0]
            if types[most_common] / len(values) > 0.8:
                return most_common
            return "mixed"

        return "unknown"

    def _detect_format(self, field_name: str, values: List[Any]) -> Optional[str]:
        """
        Detect specific format of the field values.

        Returns format hints like:
        - "iso_datetime", "date", "time"
        - "uri", "url", "email"
        - "duration_ms", "timestamp"
        - etc.
        """
        if not values:
            return None

        sample_str_values = [str(v) for v in values[:20] if v is not None]

        # Check for datetime formats
        if self._looks_like_iso_datetime(sample_str_values):
            return "iso_datetime"

        # Check for URIs
        if self._looks_like_uri(sample_str_values):
            return "uri"

        # Check for duration in milliseconds
        if "ms" in field_name.lower() or "duration" in field_name.lower():
            if all(isinstance(v, (int, float)) for v in values[:20]):
                return "duration_ms"

        # Check for boolean stored as string
        if all(str(v).lower() in ["true", "false", "yes", "no", "1", "0"] for v in sample_str_values):
            return "boolean_string"

        return None

    def _looks_like_iso_datetime(self, values: List[str]) -> bool:
        """Check if values look like ISO datetime strings."""
        iso_pattern = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}")
        matches = sum(1 for v in values if iso_pattern.match(str(v)))
        return matches / len(values) > 0.8 if values else False

    def _looks_like_uri(self, values: List[str]) -> bool:
        """Check if values look like URIs."""
        uri_patterns = ["spotify:", "http://", "https://", "://"]
        matches = sum(
            1 for v in values if any(pattern in str(v) for pattern in uri_patterns)
        )
        return matches / len(values) > 0.8 if values else False

    def _suggest_field_meaning(
        self, field_name: str, values: List[Any]
    ) -> Optional[str]:
        """
        Use heuristics to suggest the meaning/purpose of a field.

        Args:
            field_name: Name of the field
            values: Sample values

        Returns:
            Human-readable description of field meaning
        """
        name_lower = field_name.lower()

        # Timestamp/datetime fields
        if any(
            x in name_lower
            for x in ["ts", "timestamp", "time", "date", "datetime", "created", "updated"]
        ):
            return "Timestamp or date/time field"

        # Duration fields
        if any(x in name_lower for x in ["duration", "ms_played", "length", "ms"]):
            return "Duration or time period (likely in milliseconds)"

        # URI/ID fields
        if "uri" in name_lower:
            return "Unique resource identifier (Spotify URI)"

        if "_id" in name_lower or name_lower.endswith("_id"):
            return "Unique identifier"

        # Name/title fields
        if any(x in name_lower for x in ["name", "title", "label"]):
            return "Display name or title"

        # Artist/album/track
        if "artist" in name_lower:
            return "Artist name or identifier"

        if "album" in name_lower:
            return "Album name or identifier"

        if "track" in name_lower:
            return "Track/song name or identifier"

        # Content type
        if any(x in name_lower for x in ["episode", "podcast", "show"]):
            return "Podcast episode or show information"

        if any(x in name_lower for x in ["audiobook", "book"]):
            return "Audiobook information"

        # User behavior
        if any(x in name_lower for x in ["skipped", "shuffle", "reason"]):
            return "User interaction or behavior flag"

        # Location/network
        if any(x in name_lower for x in ["country", "ip", "conn"]):
            return "Location or connection information"

        if "platform" in name_lower:
            return "Playback platform or device"

        return None

    def _numeric_statistics(self, values: List[Any]) -> Dict[str, Any]:
        """Calculate statistics for numeric values."""
        numeric_values = [float(v) for v in values if isinstance(v, (int, float))]

        if not numeric_values:
            return {}

        return {
            "min": min(numeric_values),
            "max": max(numeric_values),
            "mean": round(sum(numeric_values) / len(numeric_values), 2),
            "median": round(
                sorted(numeric_values)[len(numeric_values) // 2], 2
            ),
        }

    def _generate_statistics(
        self, all_records: List[Dict[str, Any]], sample_records: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate overall dataset statistics."""
        stats = {
            "total_records": len(all_records),
            "sampled_records": len(sample_records),
        }

        # Try to find date range
        date_fields = ["ts", "timestamp", "date", "datetime"]
        for field in date_fields:
            timestamps = [r.get(field) for r in all_records if r.get(field)]
            if timestamps:
                timestamps.sort()
                stats["date_range"] = {
                    "field": field,
                    "earliest": str(timestamps[0])[:19],
                    "latest": str(timestamps[-1])[:19],
                }
                break

        return stats

    def _suggest_transformations(
        self, field_analysis: Dict[str, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Suggest useful transformations based on field analysis.

        Returns:
            List of transformation suggestions
        """
        suggestions = []

        for field_name, analysis in field_analysis.items():
            # Suggest renaming verbose field names
            if "master_metadata" in field_name:
                new_name = field_name.replace("master_metadata_", "").replace("_", "_")
                suggestions.append({
                    "type": "rename",
                    "field": field_name,
                    "suggestion": f"Rename to '{new_name.replace('album_album', 'album').replace('track_track', 'track')}'",
                    "config": f"{field_name}: {new_name.replace('album_album', 'album').replace('track_track', 'track')}",
                })

            # Suggest excluding sensitive fields
            if any(x in field_name.lower() for x in ["ip_addr", "user_agent", "password", "token"]):
                suggestions.append({
                    "type": "exclude",
                    "field": field_name,
                    "suggestion": f"Consider excluding for privacy",
                    "config": f"- {field_name}",
                })

            # Suggest processing datetime fields
            if analysis["format"] == "iso_datetime":
                suggestions.append({
                    "type": "processor",
                    "field": field_name,
                    "suggestion": "Extract date components (year, month, day, hour, day_of_week)",
                    "config": "- extract_date_components",
                })

            # Suggest converting durations
            if analysis["format"] == "duration_ms":
                suggestions.append({
                    "type": "processor",
                    "field": field_name,
                    "suggestion": "Convert to seconds and minutes",
                    "config": "- convert_duration",
                })

        return suggestions

    def print_analysis(self, format: str = "text") -> None:
        """
        Print the analysis results in a formatted way.

        Args:
            format: Output format ("text", "json", or "yaml")
        """
        if not self.analysis_result:
            print("No analysis results available. Run analyze_file() first.")
            return

        if format == "json":
            import json

            print(json.dumps(self.analysis_result, indent=2))

        elif format == "yaml":
            import yaml

            print(yaml.dump(self.analysis_result, default_flow_style=False))

        else:  # text format
            self._print_text_analysis()

    def _print_text_analysis(self) -> None:
        """Print analysis in human-readable text format."""
        result = self.analysis_result

        print("=" * 70)
        print(f"📊 JSON Structure Analysis")
        print("=" * 70)
        print(f"File: {result['file']}")
        print(f"Total Records: {result['total_records']:,}")
        print(f"Analyzed Records: {result['analyzed_records']:,}")
        print(f"Total Fields: {result['field_count']}")

        if "date_range" in result["statistics"]:
            dr = result["statistics"]["date_range"]
            print(f"\nDate Range ({dr['field']}): {dr['earliest']} to {dr['latest']}")

        print("\n" + "=" * 70)
        print("🔍 Field Analysis")
        print("=" * 70)

        for field_name, analysis in result["fields"].items():
            print(f"\n📌 {field_name}")
            print(f"   Type: {analysis['data_type']}")

            if analysis["format"]:
                print(f"   Format: {analysis['format']}")

            if analysis["meaning"]:
                print(f"   Meaning: {analysis['meaning']}")

            print(
                f"   Nulls: {analysis['null_count']} ({analysis['null_percentage']}%)"
            )
            print(f"   Unique Values: {analysis['unique_count']}")

            if analysis["sample_values"]:
                print(f"   Sample: {', '.join(str(v)[:50] for v in analysis['sample_values'][:3])}")

            if "statistics" in analysis:
                stats = analysis["statistics"]
                print(
                    f"   Range: {stats.get('min', 'N/A')} to {stats.get('max', 'N/A')}"
                )
                print(f"   Mean: {stats.get('mean', 'N/A')}")

        if result["suggestions"]:
            print("\n" + "=" * 70)
            print("💡 Transformation Suggestions")
            print("=" * 70)

            by_type = {}
            for suggestion in result["suggestions"]:
                sug_type = suggestion["type"]
                if sug_type not in by_type:
                    by_type[sug_type] = []
                by_type[sug_type].append(suggestion)

            for sug_type, suggestions in by_type.items():
                print(f"\n{sug_type.upper()}:")
                for sug in suggestions[:5]:  # Limit to 5 per type
                    print(f"  • {sug['field']}: {sug['suggestion']}")

    def generate_config_template(self) -> Dict[str, Any]:
        """
        Generate a configuration template based on analysis.

        Returns:
            Configuration dictionary that can be saved as YAML
        """
        if not self.analysis_result:
            return {}

        config = {
            "# Generated from": self.analysis_result["file"],
            "# Total records": self.analysis_result["total_records"],
            "field_mappings": {},
            "excluded_fields": [],
            "processors": [],
        }

        # Add suggestions to config
        for suggestion in self.analysis_result["suggestions"]:
            if suggestion["type"] == "rename":
                field = suggestion["field"]
                # Extract new name from config string
                if ":" in suggestion["config"]:
                    old, new = suggestion["config"].split(":")
                    config["field_mappings"][old.strip()] = new.strip()

            elif suggestion["type"] == "exclude":
                field = suggestion["field"]
                if field not in config["excluded_fields"]:
                    config["excluded_fields"].append(field)

            elif suggestion["type"] == "processor":
                processor = suggestion["config"].strip("- ")
                if processor not in config["processors"]:
                    config["processors"].append(processor)

        return config

