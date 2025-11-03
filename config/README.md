# Configuration Guide

This directory contains YAML configuration files for controlling data transformations.

## Overview

Configuration files allow you to customize how your Spotify data is processed without modifying code. You can:

- Rename fields for clarity
- Exclude sensitive or unwanted fields
- Apply data processors (computed fields)
- Configure date filtering

## Configuration Schema

### Basic Structure

```yaml
# Field renaming mappings
field_mappings:
  old_name: new_name
  another_old: another_new

# Fields to exclude from output
excluded_fields:
  - field_to_remove
  - another_field

# Processors to apply (in order)
processors:
  - processor_name_1
  - processor_name_2

# Date filtering (for merge operations)
date_filter:
  start_year: 2020
  end_year: 2025
```

### Field Mappings

Maps original field names to new names. Only mapped fields are renamed; others keep their original names.

**Example:**
```yaml
field_mappings:
  ts: timestamp
  ms_played: duration_ms
  conn_country: country
  master_metadata_track_name: track_name
```

### Excluded Fields

List of fields to remove from the output. Useful for:
- Privacy (remove IP addresses, user agents)
- Data reduction (remove redundant fields)
- Focus (exclude irrelevant information)

**Example:**
```yaml
excluded_fields:
  - ip_addr
  - user_agent_decrypted
  - offline_timestamp
```

### Processors

Processors add computed fields to each record. They run in the order listed.

**Available Processors:**

| Processor Name | Description | Fields Added |
|----------------|-------------|--------------|
| `extract_date_components` | Extract date/time parts from timestamp | year, month, day, hour, day_of_week, date |
| `convert_duration` | Convert milliseconds to readable formats | duration_seconds, duration_minutes |
| `categorize_listen_type` | Detect content type | content_type (music/podcast/audiobook) |
| `flag_skip_behavior` | Analyze skip patterns | skipped_forward, skipped_back, completed_track |

**Example:**
```yaml
processors:
  - extract_date_components
  - convert_duration
  - categorize_listen_type
```

### Date Filter

Controls date range filtering during merge operations.

**Example:**
```yaml
date_filter:
  start_year: 2020
  end_year: 2025
```

## Preset Configurations

The `presets/` directory contains ready-to-use configurations:

### spotify_raw.yaml
**Default preset** for general Spotify data processing.
- Renames verbose field names
- Excludes privacy-sensitive data
- Applies all standard processors
- Good starting point for most use cases

### podcast_data.yaml
Optimized for podcast listening analysis.
- Focuses on podcast-specific fields
- Excludes music-related fields
- Ideal for podcast-only analysis

### minimal.yaml
Minimal transformation.
- Basic field renaming only
- No computed fields
- Useful as a template for custom configs

## Using Configurations

### With CLI

```bash
# Use a preset
uv run main.py transform input.json output --preset spotify_raw

# Use custom config file
uv run main.py transform input.json output --config my_config.yaml

# Override specific settings
uv run main.py transform input.json output --preset spotify_raw --exclude-fields extra_field,another_field

# Combine config file with overrides
uv run main.py transform input.json output --config my_config.yaml --rename-fields old=new
```

### Override Syntax

**Exclude fields:**
```bash
--exclude-fields field1,field2,field3
```

**Rename fields:**
```bash
--rename-fields old1=new1,old2=new2
```

**Specify processors:**
```bash
--processors extract_date_components,convert_duration
```

## Creating Custom Configurations

### Method 1: Copy and Modify a Preset

```bash
cp config/presets/spotify_raw.yaml config/my_config.yaml
# Edit my_config.yaml with your preferences
uv run main.py transform input.json output --config config/my_config.yaml
```

### Method 2: Generate from Data

Use the `inspect` command to analyze your data and generate a config template:

```bash
# Analyze and generate config
uv run main.py inspect input.json --generate-config --output my_config.yaml

# Review and edit the generated config
# Then use it
uv run main.py transform input.json output --config my_config.yaml
```

### Method 3: Start from Scratch

Create a new YAML file with the desired structure:

```yaml
field_mappings:
  # Add your field renames here
  original_name: new_name

excluded_fields:
  # Add fields to exclude
  - unwanted_field

processors:
  # Add processors to apply
  - extract_date_components
```

## Examples

### Example 1: Privacy-Focused Config

Remove all identifying information:

```yaml
field_mappings:
  ts: timestamp
  ms_played: duration

excluded_fields:
  - ip_addr
  - user_agent_decrypted
  - conn_country
  - platform
  - offline_timestamp

processors:
  - extract_date_components
  - convert_duration
```

### Example 2: Minimal Analysis Config

Keep everything, add minimal processing:

```yaml
field_mappings: {}

excluded_fields: []

processors:
  - extract_date_components
```

### Example 3: Music-Only Config

Focus on music tracks, exclude podcasts:

```yaml
field_mappings:
  master_metadata_track_name: track
  master_metadata_album_artist_name: artist
  master_metadata_album_album_name: album

excluded_fields:
  - episode_name
  - episode_show_name
  - spotify_episode_uri
  - audiobook_title

processors:
  - extract_date_components
  - convert_duration
  - flag_skip_behavior
```

## Best Practices

1. **Start with a preset** - Use `spotify_raw.yaml` as a base
2. **Test on a sample** - Try your config on a small dataset first
3. **Use inspect** - Run `inspect` to understand your data structure before creating configs
4. **Document changes** - Add comments to your config files
5. **Version control** - Keep your custom configs in version control
6. **Privacy first** - Always exclude sensitive fields like IP addresses

## Troubleshooting

### Config Not Loading

- Check YAML syntax (indentation, colons, dashes)
- Verify file path is correct
- Use `--config` with absolute path if needed

### Processor Not Found

- Check spelling of processor name
- List available processors: see table above
- Processors are case-sensitive

### Fields Still Present After Exclusion

- Make sure field name matches exactly (case-sensitive)
- Field might be renamed before exclusion (rename happens last)
- Check if field is being added by a processor

### Unexpected Results

- Run `inspect` to see what fields exist in your data
- Try `--output-format yaml` with inspect to see full structure
- Use `minimal.yaml` preset to see raw data first

## Advanced Topics

### Processor Order Matters

Processors run in the order listed. Some processors depend on field names:

```yaml
# This works - extract_date_components looks for 'ts'
field_mappings:
  conn_country: country
processors:
  - extract_date_components

# This might not work - 'ts' was renamed
field_mappings:
  ts: timestamp
processors:
  - extract_date_components  # Might fail to find 'ts'
```

**Best Practice:** Apply processors before renaming timestamp fields.

### Creating Custom Processors

To add custom processors:

1. Create a new file in `src/processors/`
2. Follow the pattern of existing processors
3. Add to `src/processors/__init__.py`
4. Update `src/config_loader.py` processor map
5. Document in this README

## See Also

- [Architecture & Usage Guide](../docs/ARCHITECTURE.md) - Complete system documentation
- [Presets Directory](presets/) - View available presets

