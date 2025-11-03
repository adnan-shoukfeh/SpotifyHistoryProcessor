#!/usr/bin/env python3
"""
Spotify History Project - Unified CLI

A command-line interface for processing Spotify Extended Streaming History data.
This tool provides commands for merging, transforming, and analyzing your data.

Usage:
    uv run main.py merge <input_dir> <output_dir>
    uv run main.py transform <input_file> <output_basename>
    uv run main.py pipeline <input_dir> <output_dir> [--transform]

Examples:
    # Merge multiple JSON files
    uv run main.py merge data/input data/output

    # Transform merged data
    uv run main.py transform data/output/spotify_streaming_history_combined.json processed

    # Run full pipeline (merge then transform)
    uv run main.py pipeline data/input data/output --transform
"""

import argparse
import sys
from pathlib import Path

# Import from modular src/lib structure
try:
    from src.config_loader import (
        config_to_transformer_args,
        get_preset_config,
        list_presets,
        load_config,
        merge_configs,
        parse_cli_overrides,
    )
    from src.config_loader import (
        save_config as save_config_file,
    )
    from src.inspector import JSONInspector
    from src.io_utils import load_json, save_csv, save_json
    from src.merger import filter_by_date_range, load_json_files
    from src.transformer import DataTransformer
except ImportError as e:
    print(f"⚠️  Warning: Could not import modules: {e}")
    print("Some commands may not be available.")
    import traceback

    traceback.print_exc()

# Backward compatibility aliases
save_as_json = save_json
save_as_csv = save_csv


# =============================================================================
# COMMAND IMPLEMENTATIONS
# =============================================================================


def cmd_merge(args: argparse.Namespace) -> int:
    """
    Execute the merge command to combine multiple JSON files.

    Args:
        args: Parsed command-line arguments containing input_dir and output_dir

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    print("🎵 Spotify History Merger\n")

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    # Validate input directory
    if not input_dir.exists():
        print(f"❌ Error: Input directory '{input_dir}' does not exist")
        return 1

    if not input_dir.is_dir():
        print(f"❌ Error: '{input_dir}' is not a directory")
        return 1

    # Create output directory if needed
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"📂 Input directory: {input_dir}")
    print(f"📂 Output directory: {output_dir}\n")

    # Load JSON files
    print("📥 Loading JSON files...")
    all_records = load_json_files(input_dir)

    if not all_records:
        print("❌ No records loaded. Exiting.")
        return 1

    print(f"\n📊 Total records loaded: {len(all_records)}")

    # Filter by date range
    start_year = args.start_year if hasattr(args, "start_year") else 2020
    end_year = args.end_year if hasattr(args, "end_year") else 2025

    print(f"\n🔍 Filtering records ({start_year}-{end_year})...")
    filtered_records = filter_by_date_range(all_records, start_year, end_year)
    print(f"📊 Records after filtering: {len(filtered_records)}")

    # Save output files
    output_json = output_dir / "spotify_streaming_history_combined.json"
    output_csv = output_dir / "spotify_streaming_history_combined.csv"

    print("\n💾 Saving combined data...")
    save_as_json(filtered_records, output_json)
    save_as_csv(filtered_records, output_csv)

    # Print summary
    print("\n" + "=" * 60)
    print("✨ Merge Complete!")
    print("=" * 60)
    print(f"📁 Output files:")
    print(f"   • {output_json}")
    print(f"   • {output_csv}")
    print(f"\n📈 Statistics:")
    print(f"   • Total records processed: {len(all_records):,}")
    print(f"   • Records in {start_year}-{end_year} range: {len(filtered_records):,}")

    return 0


def cmd_transform(args: argparse.Namespace) -> int:
    """
    Execute the transform command to process and enrich data.

    Supports configuration via presets, custom config files, or CLI overrides.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    print("🎵 Spotify Data Transformer\n")

    input_file = Path(args.input_file)
    output_basename = args.output_basename

    # Validate input
    if not input_file.exists():
        print(f"❌ Error: Input file '{input_file}' does not exist")
        return 1

    # Load data
    records = load_json(input_file)

    # Load configuration
    config = {}

    if hasattr(args, "preset") and args.preset:
        print(f"📝 Loading preset: {args.preset}")
        try:
            config = get_preset_config(args.preset)
        except FileNotFoundError as e:
            print(f"❌ {e}")
            return 1
    elif hasattr(args, "config") and args.config:
        print(f"📝 Loading config: {args.config}")
        try:
            config = load_config(args.config)
        except Exception as e:
            print(f"❌ Error loading config: {e}")
            return 1
    else:
        # Use default spotify_raw preset
        print("📝 Using default preset: spotify_raw")
        try:
            config = get_preset_config("spotify_raw")
        except Exception:
            # Fallback to hardcoded defaults
            config = {
                "field_mappings": {
                    "ts": "timestamp",
                    "ms_played": "duration_ms",
                    "conn_country": "country",
                },
                "excluded_fields": ["ip_addr", "user_agent_decrypted"],
                "processors": [
                    "extract_date_components",
                    "convert_duration",
                    "categorize_listen_type",
                    "flag_skip_behavior",
                ],
            }

    # Apply CLI overrides
    cli_overrides = parse_cli_overrides(
        exclude_fields=getattr(args, "exclude_fields", None),
        rename_fields=getattr(args, "rename_fields", None),
        processors=getattr(args, "processors", None),
    )

    if cli_overrides:
        print("📝 Applying CLI overrides")
        config = merge_configs(config, cli_overrides)

    # Convert config to transformer arguments
    transformer_args = config_to_transformer_args(config)

    # Create transformer
    transformer = DataTransformer(**transformer_args)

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

    return 0


def cmd_pipeline(args: argparse.Namespace) -> int:
    """
    Execute the full pipeline: merge, then optionally transform.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    print("🎵 Spotify History Processing Pipeline\n")
    print("=" * 60)
    print("Step 1: Merging JSON files")
    print("=" * 60 + "\n")

    # Run merge
    exit_code = cmd_merge(args)
    if exit_code != 0:
        return exit_code

    # Optionally run transform
    if args.transform:
        print("\n" + "=" * 60)
        print("Step 2: Transforming merged data")
        print("=" * 60 + "\n")

        # Set up transform arguments
        args.input_file = str(
            Path(args.output_dir) / "spotify_streaming_history_combined.json"
        )
        args.output_basename = str(Path(args.output_dir) / "transformed_data")

        exit_code = cmd_transform(args)
        if exit_code != 0:
            return exit_code

    print("\n" + "=" * 60)
    print("✨ Pipeline Complete!")
    print("=" * 60)

    return 0


# =============================================================================
# FUTURE COMMAND TEMPLATES
# =============================================================================
#
# To add a new command, follow this pattern:
#
# 1. Create a command function:
#
# def cmd_your_command(args: argparse.Namespace) -> int:
#     """
#     Brief description of what this command does.
#
#     Args:
#         args: Parsed command-line arguments
#
#     Returns:
#         Exit code (0 for success, 1 for failure)
#     """
#     print("🎵 Your Command Name\n")
#
#     # Your command logic here
#     # Access arguments via args.argument_name
#
#     return 0  # Return 0 on success, 1 on failure
#
#
# 2. Add the command to setup_parser() in the "Add subcommands" section:
#
#     # Your new command
#     parser_yourcommand = subparsers.add_parser(
#         'yourcommand',
#         help='Brief description',
#         description='Detailed description of what the command does'
#     )
#     parser_yourcommand.add_argument('required_arg', help='Description')
#     parser_yourcommand.add_argument('--optional', help='Optional argument')
#     parser_yourcommand.set_defaults(func=cmd_your_command)
#
#
# 3. If your command uses a new script from scripts/, import it at the top:
#
#     from your_new_script import necessary_functions
#
#
# Example commands you might add:
#
# - cmd_analyze: Generate statistics and visualizations
# - cmd_export: Export data to different formats (Parquet, SQLite, etc.)
# - cmd_filter: Filter data by artist, date range, or other criteria
# - cmd_deduplicate: Remove duplicate entries
# - cmd_validate: Check data quality and integrity
# - cmd_backup: Create backups of processed data
# - cmd_stats: Show quick statistics about your listening history
#
# =============================================================================


def cmd_inspect(args: argparse.Namespace) -> int:
    """
    Inspect JSON file structure with advanced analysis.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    file_path = Path(args.file)

    if not file_path.exists():
        print(f"❌ Error: File '{file_path}' does not exist")
        return 1

    try:
        # Create inspector and analyze file
        inspector = JSONInspector()
        sample_size = getattr(args, "sample_size", 100)

        inspector.analyze_file(file_path, sample_size=sample_size)

        # Output in requested format
        output_format = getattr(args, "output_format", "text")

        if getattr(args, "generate_config", False):
            # Generate and save configuration template
            config_template = inspector.generate_config_template()

            if hasattr(args, "output") and args.output:
                save_config_file(config_template, args.output)
            else:
                # Print to stdout as YAML
                import yaml

                print(
                    yaml.dump(
                        config_template, default_flow_style=False, sort_keys=False
                    )
                )
        else:
            # Print analysis
            inspector.print_analysis(format=output_format)

        return 0

    except Exception as e:
        print(f"❌ Error inspecting file: {e}")
        import traceback

        traceback.print_exc()
        return 1


def cmd_info(args: argparse.Namespace) -> int:
    """
    Legacy info command - redirects to inspect.

    Args:
        args: Parsed command-line arguments

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    print("ℹ️  Note: 'info' command is deprecated. Use 'inspect' instead.\n")
    return cmd_inspect(args)


# =============================================================================
# CLI SETUP AND MAIN
# =============================================================================


def setup_parser() -> argparse.ArgumentParser:
    """
    Set up the command-line argument parser with all available commands.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="spotify-history",
        description="Spotify Extended Streaming History Processing Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
            Examples:
            %(prog)s merge data/input data/output
            %(prog)s transform data/output/combined.json processed
            %(prog)s pipeline data/input data/output --transform
            %(prog)s inspect data/output/spotify_streaming_history_combined.json

            For more information, see: docs/ARCHITECTURE.md or visit:
            https://github.com/adnan-shoukfeh/SpotifyHistoryProcessor
        """,
    )

    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")

    # Create subparsers for different commands
    subparsers = parser.add_subparsers(
        title="commands",
        description="Available commands",
        dest="command",
        help="Command to execute",
        required=True,
    )

    # =========================================================================
    # MERGE COMMAND
    # =========================================================================
    parser_merge = subparsers.add_parser(
        "merge",
        help="Merge multiple JSON files into one",
        description="Combine multiple Spotify Extended Streaming History JSON files into a single JSON and CSV file.",
    )
    parser_merge.add_argument(
        "input_dir", help="Directory containing JSON files to merge"
    )
    parser_merge.add_argument(
        "output_dir", help="Directory to save merged output files"
    )
    parser_merge.add_argument(
        "--start-year",
        type=int,
        default=2020,
        help="Start year for filtering (default: 2020)",
    )
    parser_merge.add_argument(
        "--end-year",
        type=int,
        default=2025,
        help="End year for filtering (default: 2025)",
    )
    parser_merge.set_defaults(func=cmd_merge)

    # =========================================================================
    # TRANSFORM COMMAND
    # =========================================================================
    parser_transform = subparsers.add_parser(
        "transform",
        help="Transform and enrich data",
        description="Process JSON data to add computed fields, rename columns, and apply transformations.",
    )
    parser_transform.add_argument("input_file", help="Input JSON file to transform")
    parser_transform.add_argument(
        "output_basename",
        help="Base name for output files (will create .json and .csv)",
    )
    available_presets = list_presets()
    presets_str = ", ".join(available_presets) if available_presets else "none"
    parser_transform.add_argument(
        "--preset",
        help=f"Use a preset configuration (available: {presets_str})",
    )
    parser_transform.add_argument(
        "--config",
        help="Path to custom YAML configuration file",
    )
    parser_transform.add_argument(
        "--exclude-fields",
        help="Comma-separated list of fields to exclude (overrides config)",
    )
    parser_transform.add_argument(
        "--rename-fields",
        help="Comma-separated old=new pairs for field renaming (overrides config)",
    )
    parser_transform.add_argument(
        "--processors",
        help="Comma-separated list of processor names to apply (overrides config)",
    )
    parser_transform.set_defaults(func=cmd_transform)

    # =========================================================================
    # PIPELINE COMMAND
    # =========================================================================
    parser_pipeline = subparsers.add_parser(
        "pipeline",
        help="Run full processing pipeline",
        description="Execute merge and optionally transform in sequence.",
    )
    parser_pipeline.add_argument(
        "input_dir", help="Directory containing JSON files to merge"
    )
    parser_pipeline.add_argument("output_dir", help="Directory to save output files")
    parser_pipeline.add_argument(
        "--transform", action="store_true", help="Also run transformation after merging"
    )
    parser_pipeline.add_argument(
        "--start-year",
        type=int,
        default=2020,
        help="Start year for filtering (default: 2020)",
    )
    parser_pipeline.add_argument(
        "--end-year",
        type=int,
        default=2025,
        help="End year for filtering (default: 2025)",
    )
    parser_pipeline.set_defaults(func=cmd_pipeline)

    # =========================================================================
    # INSPECT COMMAND (Advanced JSON analysis)
    # =========================================================================
    parser_inspect = subparsers.add_parser(
        "inspect",
        help="Inspect JSON file structure with advanced analysis",
        description="Analyze JSON data to understand field types, detect patterns, and suggest transformations.",
    )
    parser_inspect.add_argument("file", help="JSON file to inspect")
    parser_inspect.add_argument(
        "--sample-size",
        type=int,
        default=100,
        help="Number of records to sample for analysis (default: 100)",
    )
    parser_inspect.add_argument(
        "--output-format",
        choices=["text", "json", "yaml"],
        default="text",
        help="Output format for analysis results (default: text)",
    )
    parser_inspect.add_argument(
        "--generate-config",
        action="store_true",
        help="Generate a configuration template based on analysis",
    )
    parser_inspect.add_argument(
        "--output",
        help="Output file for generated config (if --generate-config is used)",
    )
    parser_inspect.set_defaults(func=cmd_inspect)

    # =========================================================================
    # INFO COMMAND (Legacy - redirects to inspect)
    # =========================================================================
    parser_info = subparsers.add_parser(
        "info",
        help="(Deprecated) Show information about a data file - use 'inspect' instead",
        description="Display metadata and summary statistics about a JSON data file.",
    )
    parser_info.add_argument("file", help="JSON file to inspect")
    parser_info.set_defaults(func=cmd_info)

    # =========================================================================
    # ADD NEW COMMANDS HERE
    # =========================================================================
    # Follow the pattern above to add new subcommands:
    #
    # parser_newcmd = subparsers.add_parser('newcmd', help='...', description='...')
    # parser_newcmd.add_argument('arg1', help='...')
    # parser_newcmd.add_argument('--option', help='...')
    # parser_newcmd.set_defaults(func=cmd_newcmd)
    #
    # Make sure to implement the corresponding cmd_newcmd() function above!
    # =========================================================================

    return parser


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    try:
        parser = setup_parser()
        args = parser.parse_args()

        # Execute the command function associated with the subparser
        return args.func(args)

    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        return 130  # Standard exit code for SIGINT

    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if "--debug" in sys.argv:
            raise
        return 1


if __name__ == "__main__":
    sys.exit(main())
