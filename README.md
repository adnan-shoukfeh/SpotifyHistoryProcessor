# Spotify History Project

A modular, configurable system for processing and analyzing Spotify Extended Streaming History data.

## Features

- **Intelligent Data Analysis** - Advanced JSON inspection with field type detection and meaning inference
- **Flexible Configuration** - YAML-based presets and custom configs
- **Modular Architecture** - Reusable core modules and extensible processors
- **Multiple Interfaces** - Python CLI, Make commands, or installed package
- **Automated Workflows** - Merge, transform, and analyze in a single pipeline

## Quick Start

### Installation

```bash
# Clone or navigate to project directory
cd Spotify_History_Project

# Install dependencies and package
make install
# or
uv pip install -e .
```

### Basic Workflow

```bash
# 1. Place your Spotify JSON files in data/input/

# 2. Inspect your data
spotify-history inspect data/input/your_file.json

# 3. Run full pipeline (merge + transform)
spotify-history pipeline data/input data/output --transform

# 4. Find processed files in data/output/
#    - spotify_streaming_history_combined.json
#    - spotify_streaming_history_combined.csv
#    - transformed_data.json
#    - transformed_data.csv
```

## Usage Examples

### Merge Multiple Files

```bash
# Combine all JSON files in input directory
spotify-history merge data/input data/output

# With date filtering
spotify-history merge data/input data/output --start-year 2022 --end-year 2024
```

### Transform Data

```bash
# Using default preset (spotify_raw)
spotify-history transform data/output/combined.json processed

# Using specific preset
spotify-history transform data/output/combined.json processed --preset podcast_data

# Using custom configuration
spotify-history transform data/output/combined.json processed --config my_config.yaml

# With CLI overrides
spotify-history transform data/output/combined.json processed --preset minimal --exclude-fields ip_addr
```

### Inspect Data

```bash
# Analyze data structure
spotify-history inspect data/input/your_file.json

# Generate config template from analysis
spotify-history inspect data/input/your_file.json --generate-config --output my_config.yaml
```

## Available Commands

| Command | Description | Quick Access |
|---------|-------------|--------------|
| `merge` | Combine multiple JSON files | `make cli-merge` |
| `transform` | Process and enrich data | `make cli-transform` |
| `inspect` | Analyze JSON structure | `make cli-info` |
| `pipeline` | Run merge + transform | `make cli-pipeline` |

Run `spotify-history --help` or `make help` for complete options.

## Project Structure

```
├── main.py                 # CLI entry point
├── src/                    # Core modules
│   ├── transformer.py
│   ├── merger.py
│   ├── inspector.py
│   └── processors/
├── lib/                    # Third-party integrations
├── config/                 # YAML configurations
│   └── presets/
├── data/                   # Data storage
│   ├── input/
│   ├── output/
│   └── test_data/
├── docs/                   # Documentation
└── scripts/                # Legacy scripts
```

## Configuration

The system uses YAML files to control transformations. Three presets are included:

- **spotify_raw** - Default with all standard processors
- **podcast_data** - Optimized for podcast analysis
- **minimal** - Basic transformation only

Create custom configurations or use CLI overrides for ad-hoc changes.

See [Configuration Guide](config/README.md) for complete documentation.

## Documentation

- **[Architecture & Usage Guide](docs/ARCHITECTURE.md)** - Complete system documentation
- **[Configuration Guide](config/README.md)** - YAML config reference
- **[Visualization Guide](docs/spotify_data_visualization_guide.md)** - Analysis examples

## Development

### Running from Source

```bash
# Using uv (recommended for development)
uv run main.py --help

# Using Make (convenience wrapper)
make help

# After installation (global command)
spotify-history --help
```

### Adding Extensions

The modular architecture makes it easy to add:
- Custom field processors
- New CLI commands
- Additional data sources
- Custom configuration presets

See [Architecture Guide](docs/ARCHITECTURE.md#extending-the-system) for details.

## Requirements

- Python >=3.12
- pandas >=2.3.3
- pyyaml >=6.0

Dependencies are automatically installed via `uv` or `pip install -e .`

## License

[Add your license here]

## Credits

Built with [uv](https://github.com/astral-sh/uv) for fast Python package management.

