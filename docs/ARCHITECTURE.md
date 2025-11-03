# Spotify History Project - Architecture & Usage Guide

## Overview

A modular, configurable system for processing Spotify Extended Streaming History data. Features intelligent JSON inspection, YAML-based configurations, and extensible data transformations.

## Quick Start

### Installation

```bash
# Install the project (enables 'spotify-history' command globally)
make install
# or
uv pip install -e .
```

### Basic Usage

**uv run (development):**
- Runs from project directory with uv
- Automatic dependency management
- Recommended for development and testing

**Make Commands (convenience):**
- Quick access to common operations
- Pre-configured paths
- Uses uv internally

**Installed Package (production):**
- Available globally after installation
- Clean command interface
- Best for finished workflows

```bash
# Show help
uv run main.py --help           # Development
make help                       # Make (uses uv)
spotify-history --help          # Installed

# Merge JSON files
uv run main.py merge data/input data/output
make cli-merge
spotify-history merge data/input data/output

# Inspect data structure
uv run main.py inspect data/output/spotify_streaming_history_combined.json
spotify-history inspect data/output/spotify_streaming_history_combined.json

# Transform with preset
uv run main.py transform data/output/spotify_streaming_history_combined.json processed --preset spotify_raw
make cli-transform
spotify-history transform data/output/spotify_streaming_history_combined.json processed --preset spotify_raw
```

---

## Project Structure

```
Spotify_History_Project/
├── main.py                       # Unified CLI entry point
├── src/                          # Core reusable modules
│   ├── __init__.py
│   ├── transformer.py            # DataTransformer class
│   ├── merger.py                 # Data merging logic
│   ├── inspector.py              # Advanced JSON analysis
│   ├── config_loader.py          # YAML configuration system
│   ├── io_utils.py               # Shared I/O functions
│   └── processors/               # Modular field processors
│       ├── __init__.py
│       ├── base.py
│       ├── datetime_processors.py
│       ├── duration_processors.py
│       ├── content_processors.py
│       └── skip_processors.py
├── lib/                          # Third-party integrations
│   ├── __init__.py
│   └── spotify_api.py            # Spotify API integration (scaffolding)
├── config/                       # Configuration files
│   ├── presets/
│   │   ├── spotify_raw.yaml      # Default configuration
│   │   ├── podcast_data.yaml     # Podcast-focused config
│   │   └── minimal.yaml          # Minimal transformation
│   └── README.md                 # Configuration guide
├── scripts/                      # Legacy scripts (backward compatible)
│   ├── merge_spotify_history.py
│   └── transform_spotify_data.py
├── data/                         # Data storage
│   ├── input/                    # Raw JSON files
│   ├── output/                   # Processed outputs
│   └── test_data/                # Test datasets
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md           # This file
│   └── spotify_data_visualization_guide.md
├── Makefile                      # Quick commands
├── pyproject.toml                # Project configuration
└── README.md                     # Project overview
```

---

## Commands

### 1. `merge` - Combine Multiple JSON Files

Merges multiple Spotify JSON files into one combined JSON and CSV file with date filtering.

**uv run:**
```bash
uv run main.py merge <input_dir> <output_dir> [OPTIONS]

# Options:
#   --start-year YEAR    Start year for filtering (default: 2020)
#   --end-year YEAR      End year for filtering (default: 2025)

# Example:
uv run main.py merge data/input data/output --start-year 2021
```

**Make:**
```bash
make cli-merge
```

**Features:**
- Loads all JSON files from input directory
- Filters records by date range
- Outputs combined JSON and CSV files
- Shows progress and statistics

---

### 2. `transform` - Process and Enrich Data

Transforms data by adding computed fields, renaming columns, and applying enrichment. Supports configuration via presets, custom configs, and CLI overrides.

**uv run:**
```bash
uv run main.py transform <input_file> <output_basename> [OPTIONS]

# Configuration Options:
#   --preset PRESET              Use a preset (spotify_raw, podcast_data, minimal)
#   --config FILE                Use custom YAML configuration
#   --exclude-fields FIELDS      Comma-separated fields to exclude
#   --rename-fields PAIRS        Comma-separated old=new pairs
#   --processors PROCS           Comma-separated processor names

# Examples:
# Basic (uses spotify_raw preset by default)
uv run main.py transform data/output/combined.json processed

# Use specific preset
uv run main.py transform data/output/combined.json processed --preset podcast_data

# Custom configuration
uv run main.py transform data/output/combined.json processed --config my_config.yaml

# Override specific settings
uv run main.py transform data/output/combined.json processed --preset minimal --exclude-fields ip_addr,platform

# Combine preset with overrides
uv run main.py transform data/output/combined.json processed --preset spotify_raw --processors extract_date_components,convert_duration
```

**Make:**
```bash
make cli-transform
```

**What it does:**
- Extracts date components (year, month, day, hour, day_of_week, date)
- Converts duration from ms to seconds and minutes
- Categorizes content type (music/podcast/audiobook)
- Flags skip behaviors (forward, back, completed)
- Renames fields for clarity (configurable)
- Excludes sensitive fields (configurable)

See [Configuration Guide](../config/README.md) for details on creating custom configs.

---

### 3. `inspect` - Advanced JSON Analysis

Analyzes JSON structure with intelligent field detection, type inference, and transformation suggestions. Can generate configuration templates automatically.

**uv run:**
```bash
uv run main.py inspect <file> [OPTIONS]

# Options:
#   --sample-size N          Records to analyze (default: 100)
#   --output-format FORMAT   Output format: text, json, or yaml (default: text)
#   --generate-config        Generate configuration template
#   --output FILE            Save generated config to file

# Examples:
# Basic inspection
uv run main.py inspect data/output/combined.json

# Analyze more records
uv run main.py inspect data/output/combined.json --sample-size 500

# Generate config template
uv run main.py inspect data/output/combined.json --generate-config --output my_config.yaml

# Get JSON output for automation
uv run main.py inspect data/output/combined.json --output-format json
```

**Features:**
- **Field Analysis:** Type detection, null percentages, unique value counts
- **Format Detection:** Identifies timestamps, URIs, durations, etc.
- **Meaning Inference:** Suggests field purposes based on names and values
- **Statistics:** Numeric ranges, date ranges, sample values
- **Transformation Suggestions:** Recommends useful transformations
- **Config Generation:** Creates ready-to-use YAML configuration files

**Output includes:**
- Total records and date range
- Detailed field analysis:
  - Data type and format
  - Meaning/purpose suggestions
  - Null percentages and unique counts
  - Sample values
  - Statistics for numeric fields
- Transformation suggestions:
  - Fields to rename
  - Fields to exclude (privacy)
  - Processors to apply

---

### 4. `pipeline` - Run Full Workflow

Executes merge and optionally transform in sequence.

**uv run:**
```bash
uv run main.py pipeline <input_dir> <output_dir> [OPTIONS]

# Options:
#   --transform         Also run transformation after merging
#   --start-year YEAR   Start year for filtering (default: 2020)
#   --end-year YEAR     End year for filtering (default: 2025)

# Examples:
# Just merge
uv run main.py pipeline data/input data/output

# Merge and transform
uv run main.py pipeline data/input data/output --transform
```

**Make:**
```bash
make cli-pipeline
```

---

## Architecture Design

### Core Principles

1. **Modularity**: Logic separated into reusable `src/` modules
2. **Configurability**: YAML configs eliminate code changes
3. **Extensibility**: Easy to add processors, commands, and features
4. **Discoverability**: `inspect` command helps understand data
5. **Backward Compatibility**: Legacy scripts still functional

### Data Flow

```
Raw JSON → Merge → Filter → Transform → Enriched JSON/CSV
                              ↑
                         YAML Config
                         (presets or custom)
                              ↑
                         CLI Overrides
```

### Transformation Pipeline

The `DataTransformer` applies changes in this order:

1. **Field Processors** - Add computed fields (extract_date_components, convert_duration, etc.)
2. **API Enrichment** - Add data from external APIs (optional)
3. **Field Renaming** - Rename fields per configuration
4. **Field Exclusion** - Remove specified fields

### Available Processors

| Processor | Description | Fields Added |
|-----------|-------------|--------------|
| `extract_date_components` | Extract date/time parts from timestamp | year, month, day, hour, day_of_week, date |
| `convert_duration` | Convert milliseconds to readable formats | duration_seconds, duration_minutes |
| `categorize_listen_type` | Detect content type | content_type (music/podcast/audiobook) |
| `flag_skip_behavior` | Analyze skip patterns | skipped_forward, skipped_back, completed_track |

### Configuration System

Configurations are YAML files that control transformations:

```yaml
field_mappings:
  ts: timestamp
  ms_played: duration_ms

excluded_fields:
  - ip_addr
  - user_agent_decrypted

processors:
  - extract_date_components
  - convert_duration

date_filter:
  start_year: 2020
  end_year: 2025
```

**Preset Configurations:**

- `spotify_raw.yaml` - Default preset with all standard processors
- `podcast_data.yaml` - Optimized for podcast analysis
- `minimal.yaml` - Basic transformation only

**Using Configurations:**

```bash
# Use preset
uv run main.py transform input.json output --preset spotify_raw

# Custom config
uv run main.py transform input.json output --config my_config.yaml

# Override specific settings
uv run main.py transform input.json output --preset spotify_raw --exclude-fields field1,field2
```

See [Configuration Guide](../config/README.md) for complete documentation.

---

## Extending the System

### Adding a New Processor

1. **Create processor file** in `src/processors/`:

```python
# src/processors/my_processor.py
def my_custom_processor(record):
    """Process a record and return new fields."""
    return {
        "new_field": compute_value(record)
    }
```

2. **Add to `src/processors/__init__.py`**:

```python
from .my_processor import my_custom_processor

__all__ = [..., "my_custom_processor"]
```

3. **Register in `src/config_loader.py`**:

```python
processors_map = {
    ...,
    "my_custom_processor": my_custom_processor,
}
```

4. **Document in `config/README.md`**

5. **Use in configurations**:

```yaml
processors:
  - my_custom_processor
```

### Adding a New Command

1. **Create command function** in `main.py`:

```python
def cmd_your_command(args: argparse.Namespace) -> int:
    """Command implementation."""
    print("🎵 Your Command\n")
    # Your logic here
    return 0
```

2. **Register in `setup_parser()`**:

```python
parser_cmd = subparsers.add_parser('your-command', help='...')
parser_cmd.add_argument('arg', help='...')
parser_cmd.set_defaults(func=cmd_your_command)
```

3. **Add Makefile target** (optional):

```makefile
cli-your-command:
	$(PYTHON) main.py your-command [arguments]
```

4. **Update help text** in Makefile

---

## Key Benefits

1. **Reusability** - Core logic in `src/` can be imported anywhere
2. **Configurability** - YAML configs eliminate code modifications
3. **Flexibility** - Supports presets, custom configs, and CLI overrides
4. **Discoverability** - `inspect` command reveals data structure
5. **Maintainability** - Modular design makes changes easy
6. **Backward Compatibility** - Legacy scripts remain functional

---

## Tips & Best Practices

1. **Use `inspect` first** - Understand your data before transforming
2. **Start with presets** - Use `spotify_raw.yaml` as a base
3. **Test on samples** - Try configurations on small datasets first
4. **Use pipeline** - Most efficient for merge + transform workflow
5. **Version control configs** - Keep custom configurations in git
6. **Privacy first** - Always exclude sensitive fields like IP addresses

---

## Troubleshooting

### Import Errors

Ensure you're running from project root with uv:
```bash
cd /path/to/Spotify_History_Project
uv run main.py --help
```

### Configuration Not Loading

- Check YAML syntax (indentation, colons)
- Verify file path is correct
- Use absolute path if needed

### Processor Not Found

- Check spelling (case-sensitive)
- Ensure processor is registered in `config_loader.py`
- See available processors in table above

### Unexpected Results

- Run `inspect` to see actual data structure
- Try `minimal.yaml` preset first
- Check processor order matters

---

## See Also

- [Configuration Guide](../config/README.md) - Complete YAML config documentation
- [Spotify API Guide](https://developer.spotify.com/documentation/web-api/) - For API enrichment
- [Data Visualization Guide](spotify_data_visualization_guide.md) - Analysis examples
