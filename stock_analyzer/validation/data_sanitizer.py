"""
Data sanitization utilities for cleaning and normalizing data formats.
"""
import re
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal, InvalidOperation
import logging

logger = logging.getLogger(__name__)


class DataSanitizer:
    """
    Cleans and normalizes data formats for consistent processing.
    """
    
    def __init__(self):
        self.sanitization_log = []
    
    def sanitize_string(self, value: Any, max_length: Optional[int] = None) -> str:
        """
        Sanitize string values by trimming whitespace and handling None values.
        
        Args:
            value: Value to sanitize
            max_length: Maximum allowed length
            
        Returns:
            Sanitized string
        """
        if value is None:
            return ""
        
        # Convert to string and strip whitespace
        sanitized = str(value).strip()
        
        # Remove extra whitespace
        sanitized = re.sub(r'\s+', ' ', sanitized)
        
        # Truncate if max_length specified
        if max_length and len(sanitized) > max_length:
            sanitized = sanitized[:max_length].strip()
            self.sanitization_log.append(f"Truncated string to {max_length} characters")
        
        return sanitized
    
    def sanitize_symbol(self, symbol: Any) -> str:
        """
        Sanitize stock symbol by converting to uppercase and removing invalid characters.
        
        Args:
            symbol: Stock symbol to sanitize
            
        Returns:
            Sanitized stock symbol
        """
        if symbol is None:
            return ""
        
        # Convert to string, strip, and uppercase
        sanitized = str(symbol).strip().upper()
        
        # Remove non-alphanumeric characters except dots and hyphens
        sanitized = re.sub(r'[^A-Z0-9.\-]', '', sanitized)
        
        # Limit length to reasonable symbol length
        if len(sanitized) > 20:
            sanitized = sanitized[:20]
            self.sanitization_log.append("Truncated symbol to 20 characters")
        
        return sanitized
    
    def sanitize_numeric(self, value: Any, allow_negative: bool = True, decimal_places: Optional[int] = None) -> Optional[float]:
        """
        Sanitize numeric values by handling various input formats.
        
        Args:
            value: Value to sanitize
            allow_negative: Whether negative values are allowed
            decimal_places: Number of decimal places to round to
            
        Returns:
            Sanitized numeric value or None if invalid
        """
        if value is None or value == "":
            return None
        
        try:
            # Handle string representations
            if isinstance(value, str):
                # Remove commas and currency symbols
                cleaned = re.sub(r'[,$₹]', '', value.strip())
                
                # Handle percentage strings
                if cleaned.endswith('%'):
                    cleaned = cleaned[:-1]
                    numeric_value = float(cleaned)
                else:
                    numeric_value = float(cleaned)
            else:
                numeric_value = float(value)
            
            # Check for negative values if not allowed
            if not allow_negative and numeric_value < 0:
                self.sanitization_log.append(f"Converted negative value {numeric_value} to None")
                return None
            
            # Round to specified decimal places
            if decimal_places is not None:
                numeric_value = round(numeric_value, decimal_places)
            
            return numeric_value
            
        except (ValueError, TypeError, InvalidOperation) as e:
            self.sanitization_log.append(f"Failed to sanitize numeric value '{value}': {str(e)}")
            return None
    
    def sanitize_integer(self, value: Any, allow_negative: bool = True) -> Optional[int]:
        """
        Sanitize integer values.
        
        Args:
            value: Value to sanitize
            allow_negative: Whether negative values are allowed
            
        Returns:
            Sanitized integer value or None if invalid
        """
        numeric_value = self.sanitize_numeric(value, allow_negative)
        
        if numeric_value is None:
            return None
        
        try:
            return int(numeric_value)
        except (ValueError, OverflowError):
            self.sanitization_log.append(f"Failed to convert {numeric_value} to integer")
            return None
    
    def sanitize_percentage(self, value: Any) -> Optional[float]:
        """
        Sanitize percentage values, handling both decimal and percentage formats.
        
        Args:
            value: Percentage value to sanitize
            
        Returns:
            Sanitized percentage as decimal (0-100 range)
        """
        if value is None or value == "":
            return None
        
        try:
            if isinstance(value, str):
                cleaned = value.strip()
                
                # Handle percentage format (e.g., "15.5%")
                if cleaned.endswith('%'):
                    return self.sanitize_numeric(cleaned[:-1], allow_negative=False, decimal_places=2)
                
                # Handle decimal format (e.g., "0.155" -> 15.5%)
                numeric_value = self.sanitize_numeric(cleaned, allow_negative=False, decimal_places=4)
                if numeric_value is not None and numeric_value <= 1.0:
                    return round(numeric_value * 100, 2)
                
                return numeric_value
            
            else:
                numeric_value = float(value)
                
                # Convert decimal to percentage if value is <= 1
                if 0 <= numeric_value <= 1:
                    return round(numeric_value * 100, 2)
                
                return round(numeric_value, 2) if numeric_value >= 0 else None
                
        except (ValueError, TypeError):
            self.sanitization_log.append(f"Failed to sanitize percentage value '{value}'")
            return None
    
    def sanitize_dict(self, data: Dict[str, Any], field_sanitizers: Dict[str, callable]) -> Dict[str, Any]:
        """
        Sanitize dictionary data using field-specific sanitizers.
        
        Args:
            data: Dictionary to sanitize
            field_sanitizers: Mapping of field names to sanitizer functions
            
        Returns:
            Sanitized dictionary
        """
        sanitized = {}
        
        for key, value in data.items():
            if key in field_sanitizers:
                try:
                    sanitized[key] = field_sanitizers[key](value)
                except Exception as e:
                    self.sanitization_log.append(f"Error sanitizing field '{key}': {str(e)}")
                    sanitized[key] = value
            else:
                sanitized[key] = value
        
        return sanitized
    
    def remove_null_values(self, data: Union[Dict, List], replace_with: Any = None) -> Union[Dict, List]:
        """
        Remove or replace null/None values from data structures.
        
        Args:
            data: Data structure to clean
            replace_with: Value to replace None with (if None, removes the key)
            
        Returns:
            Cleaned data structure
        """
        if isinstance(data, dict):
            cleaned = {}
            for key, value in data.items():
                if value is None:
                    if replace_with is not None:
                        cleaned[key] = replace_with
                    # Otherwise, skip the key (remove it)
                else:
                    if isinstance(value, (dict, list)):
                        cleaned[key] = self.remove_null_values(value, replace_with)
                    else:
                        cleaned[key] = value
            return cleaned
        
        elif isinstance(data, list):
            cleaned = []
            for item in data:
                if item is None:
                    if replace_with is not None:
                        cleaned.append(replace_with)
                    # Otherwise, skip the item
                else:
                    if isinstance(item, (dict, list)):
                        cleaned.append(self.remove_null_values(item, replace_with))
                    else:
                        cleaned.append(item)
            return cleaned
        
        return data
    
    def get_sanitization_log(self) -> List[str]:
        """Get log of sanitization operations performed."""
        return self.sanitization_log.copy()
    
    def clear_log(self):
        """Clear the sanitization log."""
        self.sanitization_log.clear()