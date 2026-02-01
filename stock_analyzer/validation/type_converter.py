"""
Type conversion utilities for handling data type mismatches and conversions.
"""
from datetime import datetime, date
from typing import Any, Optional, Union, Type, get_origin, get_args
import logging
from decimal import Decimal, InvalidOperation

logger = logging.getLogger(__name__)


class ConversionError(Exception):
    """Exception raised when type conversion fails."""
    pass


class TypeConverter:
    """
    Handles type conversion with error handling and logging.
    """
    
    def __init__(self):
        self.conversion_log = []
    
    def convert_to_type(self, value: Any, target_type: Type, field_name: str = "unknown") -> Any:
        """
        Convert value to target type with comprehensive error handling.
        
        Args:
            value: Value to convert
            target_type: Target type to convert to
            field_name: Name of the field being converted (for logging)
            
        Returns:
            Converted value
            
        Raises:
            ConversionError: If conversion fails
        """
        if value is None:
            return None
        
        # Handle Optional types
        origin = get_origin(target_type)
        if origin is Union:
            args = get_args(target_type)
            if len(args) == 2 and type(None) in args:
                # This is Optional[T]
                target_type = args[0] if args[1] is type(None) else args[1]
        
        try:
            # If already correct type, return as-is
            if isinstance(value, target_type):
                return value
            
            # String conversions
            if target_type == str:
                return self._convert_to_string(value, field_name)
            
            # Numeric conversions
            elif target_type == int:
                return self._convert_to_int(value, field_name)
            
            elif target_type == float:
                return self._convert_to_float(value, field_name)
            
            # Boolean conversions
            elif target_type == bool:
                return self._convert_to_bool(value, field_name)
            
            # Date/datetime conversions
            elif target_type == datetime:
                return self._convert_to_datetime(value, field_name)
            
            elif target_type == date:
                return self._convert_to_date(value, field_name)
            
            # Decimal conversions
            elif target_type == Decimal:
                return self._convert_to_decimal(value, field_name)
            
            else:
                # Try direct conversion
                return target_type(value)
                
        except Exception as e:
            error_msg = f"Failed to convert field '{field_name}' from {type(value).__name__} to {target_type.__name__}: {str(e)}"
            self.conversion_log.append(error_msg)
            logger.error(error_msg)
            raise ConversionError(error_msg)
    
    def _convert_to_string(self, value: Any, field_name: str) -> str:
        """Convert value to string."""
        if value is None:
            return ""
        
        result = str(value).strip()
        self.conversion_log.append(f"Converted field '{field_name}' to string")
        return result
    
    def _convert_to_int(self, value: Any, field_name: str) -> int:
        """Convert value to integer."""
        if isinstance(value, str):
            # Remove common formatting
            cleaned = value.strip().replace(',', '').replace('₹', '').replace('$', '')
            
            # Handle percentage strings
            if cleaned.endswith('%'):
                cleaned = cleaned[:-1]
            
            # Try to convert to float first, then int
            try:
                float_val = float(cleaned)
                result = int(float_val)
                self.conversion_log.append(f"Converted field '{field_name}' from string to int")
                return result
            except ValueError:
                raise ConversionError(f"Cannot convert string '{value}' to integer")
        
        elif isinstance(value, float):
            result = int(value)
            self.conversion_log.append(f"Converted field '{field_name}' from float to int")
            return result
        
        elif isinstance(value, bool):
            result = int(value)
            self.conversion_log.append(f"Converted field '{field_name}' from bool to int")
            return result
        
        else:
            return int(value)
    
    def _convert_to_float(self, value: Any, field_name: str) -> float:
        """Convert value to float."""
        if isinstance(value, str):
            # Remove common formatting
            cleaned = value.strip().replace(',', '').replace('₹', '').replace('$', '')
            
            # Handle percentage strings
            if cleaned.endswith('%'):
                cleaned = cleaned[:-1]
                result = float(cleaned)
                self.conversion_log.append(f"Converted field '{field_name}' from percentage string to float")
                return result
            
            try:
                result = float(cleaned)
                self.conversion_log.append(f"Converted field '{field_name}' from string to float")
                return result
            except ValueError:
                raise ConversionError(f"Cannot convert string '{value}' to float")
        
        elif isinstance(value, int):
            result = float(value)
            self.conversion_log.append(f"Converted field '{field_name}' from int to float")
            return result
        
        elif isinstance(value, bool):
            result = float(value)
            self.conversion_log.append(f"Converted field '{field_name}' from bool to float")
            return result
        
        else:
            return float(value)
    
    def _convert_to_bool(self, value: Any, field_name: str) -> bool:
        """Convert value to boolean."""
        if isinstance(value, str):
            lower_val = value.strip().lower()
            if lower_val in ('true', '1', 'yes', 'on', 'enabled'):
                result = True
            elif lower_val in ('false', '0', 'no', 'off', 'disabled', ''):
                result = False
            else:
                raise ConversionError(f"Cannot convert string '{value}' to boolean")
            
            self.conversion_log.append(f"Converted field '{field_name}' from string to bool")
            return result
        
        elif isinstance(value, (int, float)):
            result = bool(value)
            self.conversion_log.append(f"Converted field '{field_name}' from numeric to bool")
            return result
        
        else:
            return bool(value)
    
    def _convert_to_datetime(self, value: Any, field_name: str) -> datetime:
        """Convert value to datetime."""
        if isinstance(value, str):
            # Try common datetime formats
            formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%dT%H:%M:%S',
                '%Y-%m-%d %H:%M:%S.%f',
                '%Y-%m-%dT%H:%M:%S.%f',
                '%Y-%m-%dT%H:%M:%SZ',
                '%Y-%m-%d',
                '%d/%m/%Y',
                '%m/%d/%Y',
                '%d-%m-%Y',
                '%m-%d-%Y'
            ]
            
            for fmt in formats:
                try:
                    result = datetime.strptime(value.strip(), fmt)
                    self.conversion_log.append(f"Converted field '{field_name}' from string to datetime")
                    return result
                except ValueError:
                    continue
            
            raise ConversionError(f"Cannot parse datetime string '{value}'")
        
        elif isinstance(value, date):
            result = datetime.combine(value, datetime.min.time())
            self.conversion_log.append(f"Converted field '{field_name}' from date to datetime")
            return result
        
        elif isinstance(value, (int, float)):
            # Assume Unix timestamp
            result = datetime.fromtimestamp(value)
            self.conversion_log.append(f"Converted field '{field_name}' from timestamp to datetime")
            return result
        
        else:
            raise ConversionError(f"Cannot convert {type(value).__name__} to datetime")
    
    def _convert_to_date(self, value: Any, field_name: str) -> date:
        """Convert value to date."""
        if isinstance(value, str):
            # Try common date formats
            formats = [
                '%Y-%m-%d',
                '%d/%m/%Y',
                '%m/%d/%Y',
                '%d-%m-%Y',
                '%m-%d-%Y'
            ]
            
            for fmt in formats:
                try:
                    result = datetime.strptime(value.strip(), fmt).date()
                    self.conversion_log.append(f"Converted field '{field_name}' from string to date")
                    return result
                except ValueError:
                    continue
            
            raise ConversionError(f"Cannot parse date string '{value}'")
        
        elif isinstance(value, datetime):
            result = value.date()
            self.conversion_log.append(f"Converted field '{field_name}' from datetime to date")
            return result
        
        elif isinstance(value, (int, float)):
            # Assume Unix timestamp
            result = datetime.fromtimestamp(value).date()
            self.conversion_log.append(f"Converted field '{field_name}' from timestamp to date")
            return result
        
        else:
            raise ConversionError(f"Cannot convert {type(value).__name__} to date")
    
    def _convert_to_decimal(self, value: Any, field_name: str) -> Decimal:
        """Convert value to Decimal."""
        try:
            if isinstance(value, str):
                # Clean string value
                cleaned = value.strip().replace(',', '').replace('₹', '').replace('$', '')
                result = Decimal(cleaned)
            else:
                result = Decimal(str(value))
            
            self.conversion_log.append(f"Converted field '{field_name}' to Decimal")
            return result
            
        except (InvalidOperation, ValueError) as e:
            raise ConversionError(f"Cannot convert '{value}' to Decimal: {str(e)}")
    
    def safe_convert(self, value: Any, target_type: Type, default: Any = None, field_name: str = "unknown") -> Any:
        """
        Safely convert value to target type, returning default on failure.
        
        Args:
            value: Value to convert
            target_type: Target type
            default: Default value to return on conversion failure
            field_name: Field name for logging
            
        Returns:
            Converted value or default
        """
        try:
            return self.convert_to_type(value, target_type, field_name)
        except ConversionError:
            self.conversion_log.append(f"Using default value for field '{field_name}' due to conversion failure")
            return default
    
    def get_conversion_log(self) -> list:
        """Get log of conversion operations."""
        return self.conversion_log.copy()
    
    def clear_log(self):
        """Clear the conversion log."""
        self.conversion_log.clear()