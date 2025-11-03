"""
Base Field Processor

Defines the interface for field processing functions.
"""

from typing import Any, Dict


class FieldProcessor:
    """
    Base class for field processors.
    
    Field processors are functions that take a record dictionary and return
    a dictionary of new fields to add to the record.
    
    All processor functions should:
    - Be static methods
    - Take a Dict[str, Any] as input (the record)
    - Return a Dict[str, Any] (new fields to add)
    - Handle errors gracefully (return empty dict on failure)
    - Not modify the original record
    """
    
    @staticmethod
    def process(record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a record and return new fields.
        
        Args:
            record: Original record dictionary
            
        Returns:
            Dictionary of new fields to add to the record
        """
        raise NotImplementedError("Subclasses must implement process()")

