"""
Data Transformer

Main transformation pipeline for processing Spotify data records.
"""

from typing import Any, Callable, Dict, List, Optional


class DataTransformer:
    """
    Main transformation pipeline that orchestrates all processing.
    
    The pipeline applies transformations in this order:
    1. Apply field processors (add new computed fields)
    2. Apply API enrichment (if configured)
    3. Rename fields according to mappings
    4. Remove excluded fields
    """

    def __init__(
        self,
        field_mappings: Optional[Dict[str, str]] = None,
        excluded_fields: Optional[List[str]] = None,
        processors: Optional[List[Callable]] = None,
        api_enricher: Optional[Any] = None,
    ):
        """
        Initialize the transformer with configuration.

        Args:
            field_mappings: Dictionary mapping old field names to new names
            excluded_fields: List of field names to exclude from output
            processors: List of processor functions to apply (in order)
            api_enricher: Optional API enricher instance with enrich_record() method
        """
        self.field_mappings = field_mappings or {}
        self.excluded_fields = set(excluded_fields or [])
        self.processors = processors or []
        self.api_enricher = api_enricher

    def transform_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform a single record through the pipeline.

        Processing steps:
        1. Apply field processors (add new fields)
        2. Apply API enrichment (if configured)
        3. Rename fields according to mappings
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
                if new_fields:
                    transformed.update(new_fields)
            except Exception as e:
                processor_name = getattr(processor, "__name__", str(processor))
                print(f"⚠️  Warning: Processor {processor_name} failed: {e}")

        # Step 2: Apply API enrichment if available
        if self.api_enricher:
            try:
                enriched_fields = self.api_enricher.enrich_record(record)
                if enriched_fields:
                    transformed.update(enriched_fields)
            except Exception as e:
                print(f"⚠️  Warning: API enrichment failed: {e}")

        # Step 3: Rename fields according to mappings
        for old_name, new_name in self.field_mappings.items():
            if old_name in transformed:
                transformed[new_name] = transformed.pop(old_name)

        # Step 4: Remove excluded fields
        for field in self.excluded_fields:
            transformed.pop(field, None)

        return transformed

    def transform_dataset(
        self, records: List[Dict[str, Any]], show_progress: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Transform an entire dataset.

        Args:
            records: List of record dictionaries
            show_progress: Whether to print progress updates

        Returns:
            List of transformed records
        """
        transformed_records = []
        total = len(records)

        for i, record in enumerate(records, 1):
            if show_progress and i % 1000 == 0:
                print(f"  Processing record {i}/{total}...")

            transformed = self.transform_record(record)
            transformed_records.append(transformed)

        return transformed_records

    def add_processor(self, processor: Callable) -> None:
        """
        Add a processor to the pipeline.
        
        Args:
            processor: Processor function to add
        """
        self.processors.append(processor)

    def remove_processor(self, processor: Callable) -> None:
        """
        Remove a processor from the pipeline.
        
        Args:
            processor: Processor function to remove
        """
        if processor in self.processors:
            self.processors.remove(processor)

    def add_field_mapping(self, old_name: str, new_name: str) -> None:
        """
        Add a field renaming mapping.
        
        Args:
            old_name: Original field name
            new_name: New field name
        """
        self.field_mappings[old_name] = new_name

    def add_excluded_field(self, field_name: str) -> None:
        """
        Add a field to the exclusion list.
        
        Args:
            field_name: Name of field to exclude
        """
        self.excluded_fields.add(field_name)

    def get_config(self) -> Dict[str, Any]:
        """
        Get the current configuration as a dictionary.
        
        Returns:
            Configuration dictionary
        """
        return {
            "field_mappings": self.field_mappings,
            "excluded_fields": list(self.excluded_fields),
            "processors": [
                getattr(p, "__name__", str(p)) for p in self.processors
            ],
            "has_api_enricher": self.api_enricher is not None,
        }

