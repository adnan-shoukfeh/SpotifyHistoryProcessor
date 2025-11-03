"""
Configuration Loader

Functions for loading and managing YAML configuration files.
"""

import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_config(config_path: Path | str) -> Dict[str, Any]:
    """
    Load configuration from a YAML file.
    
    Args:
        config_path: Path to YAML configuration file
        
    Returns:
        Configuration dictionary
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If config file isn't valid YAML
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    if config is None:
        config = {}
    
    # Validate basic structure
    if not isinstance(config, dict):
        raise ValueError(f"Invalid configuration format in {config_path}")
    
    return config


def get_preset_config(preset_name: str) -> Dict[str, Any]:
    """
    Load a preset configuration by name.
    
    Looks for preset in config/presets/{preset_name}.yaml
    
    Args:
        preset_name: Name of the preset (without .yaml extension)
        
    Returns:
        Configuration dictionary
        
    Raises:
        FileNotFoundError: If preset doesn't exist
    """
    # Get the project root (assuming this file is in src/)
    project_root = Path(__file__).parent.parent
    preset_path = project_root / "config" / "presets" / f"{preset_name}.yaml"
    
    if not preset_path.exists():
        available_presets = list_presets()
        raise FileNotFoundError(
            f"Preset '{preset_name}' not found. Available presets: {', '.join(available_presets)}"
        )
    
    return load_config(preset_path)


def list_presets() -> List[str]:
    """
    List all available preset configurations.
    
    Returns:
        List of preset names (without .yaml extension)
    """
    project_root = Path(__file__).parent.parent
    preset_dir = project_root / "config" / "presets"
    
    if not preset_dir.exists():
        return []
    
    presets = []
    for preset_file in preset_dir.glob("*.yaml"):
        presets.append(preset_file.stem)
    
    return sorted(presets)


def merge_configs(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge two configuration dictionaries, with override taking precedence.
    
    For lists, the override replaces the base.
    For dicts, they are recursively merged.
    
    Args:
        base: Base configuration dictionary
        override: Override configuration dictionary
        
    Returns:
        Merged configuration dictionary
    """
    merged = base.copy()
    
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            # Recursively merge nested dicts
            merged[key] = merge_configs(merged[key], value)
        else:
            # Override value (including lists)
            merged[key] = value
    
    return merged


def parse_cli_overrides(
    exclude_fields: Optional[str] = None,
    rename_fields: Optional[str] = None,
    processors: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Parse CLI override flags into a configuration dictionary.
    
    Args:
        exclude_fields: Comma-separated list of fields to exclude
        rename_fields: Comma-separated list of old=new pairs
        processors: Comma-separated list of processor names
        
    Returns:
        Configuration dictionary with overrides
    """
    config = {}
    
    if exclude_fields:
        config["excluded_fields"] = [f.strip() for f in exclude_fields.split(",")]
    
    if rename_fields:
        field_mappings = {}
        for pair in rename_fields.split(","):
            if "=" in pair:
                old, new = pair.split("=", 1)
                field_mappings[old.strip()] = new.strip()
        if field_mappings:
            config["field_mappings"] = field_mappings
    
    if processors:
        config["processors"] = [p.strip() for p in processors.split(",")]
    
    return config


def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate a configuration dictionary.
    
    Checks for:
    - Valid keys
    - Proper data types
    - Valid processor names
    
    Args:
        config: Configuration dictionary to validate
        
    Returns:
        True if valid
        
    Raises:
        ValueError: If configuration is invalid
    """
    valid_keys = {
        "field_mappings",
        "excluded_fields",
        "processors",
        "date_filter",
        "api_config",
    }
    
    for key in config.keys():
        if key not in valid_keys:
            print(f"⚠️  Warning: Unknown configuration key: {key}")
    
    # Validate field_mappings
    if "field_mappings" in config:
        if not isinstance(config["field_mappings"], dict):
            raise ValueError("field_mappings must be a dictionary")
    
    # Validate excluded_fields
    if "excluded_fields" in config:
        if not isinstance(config["excluded_fields"], list):
            raise ValueError("excluded_fields must be a list")
    
    # Validate processors
    if "processors" in config:
        if not isinstance(config["processors"], list):
            raise ValueError("processors must be a list")
    
    # Validate date_filter
    if "date_filter" in config:
        if not isinstance(config["date_filter"], dict):
            raise ValueError("date_filter must be a dictionary")
        
        date_filter = config["date_filter"]
        if "start_year" in date_filter and not isinstance(date_filter["start_year"], int):
            raise ValueError("start_year must be an integer")
        if "end_year" in date_filter and not isinstance(date_filter["end_year"], int):
            raise ValueError("end_year must be an integer")
    
    return True


def get_processor_by_name(processor_name: str):
    """
    Get a processor function by its name.
    
    Args:
        processor_name: Name of the processor
        
    Returns:
        Processor function
        
    Raises:
        ValueError: If processor name is not recognized
    """
    from .processors import (
        extract_date_components,
        convert_duration,
        categorize_listen_type,
        flag_skip_behavior,
    )
    
    processors_map = {
        "extract_date_components": extract_date_components,
        "convert_duration": convert_duration,
        "categorize_listen_type": categorize_listen_type,
        "flag_skip_behavior": flag_skip_behavior,
    }
    
    if processor_name not in processors_map:
        available = ", ".join(processors_map.keys())
        raise ValueError(
            f"Unknown processor: {processor_name}. Available: {available}"
        )
    
    return processors_map[processor_name]


def config_to_transformer_args(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert a configuration dictionary to DataTransformer constructor arguments.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Dictionary of arguments for DataTransformer
    """
    args = {}
    
    if "field_mappings" in config:
        args["field_mappings"] = config["field_mappings"]
    
    if "excluded_fields" in config:
        args["excluded_fields"] = config["excluded_fields"]
    
    if "processors" in config:
        processor_functions = []
        for processor_name in config["processors"]:
            try:
                processor_functions.append(get_processor_by_name(processor_name))
            except ValueError as e:
                print(f"⚠️  {e}")
        args["processors"] = processor_functions
    
    return args


def save_config(config: Dict[str, Any], output_path: Path | str) -> None:
    """
    Save a configuration dictionary to a YAML file.
    
    Args:
        config: Configuration dictionary
        output_path: Path to save YAML file
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False, indent=2)
    
    print(f"✅ Configuration saved to {output_path}")

