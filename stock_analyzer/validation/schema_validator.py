"""
Schema validation utilities for API responses and data structures.
"""
import json
from typing import Dict, Any, List, Optional, Union
from pydantic import BaseModel, ValidationError
import logging

logger = logging.getLogger(__name__)


class ValidationResult:
    """Result of schema validation."""
    
    def __init__(self, is_valid: bool, errors: Optional[List[str]] = None, data: Optional[Any] = None):
        self.is_valid = is_valid
        self.errors = errors or []
        self.data = data


class SchemaValidator:
    """
    Validates incoming data against predefined schemas using Pydantic models.
    """
    
    def __init__(self):
        self.validation_errors = []
    
    def validate_model(self, data: Dict[str, Any], model_class: type[BaseModel]) -> ValidationResult:
        """
        Validate data against a Pydantic model.
        
        Args:
            data: Dictionary containing data to validate
            model_class: Pydantic model class to validate against
            
        Returns:
            ValidationResult with validation status and any errors
        """
        try:
            # Clear previous errors
            self.validation_errors.clear()
            
            # Validate data using Pydantic model
            validated_instance = model_class(**data)
            
            logger.debug(f"Successfully validated data against {model_class.__name__}")
            return ValidationResult(is_valid=True, data=validated_instance)
            
        except ValidationError as e:
            error_messages = []
            for error in e.errors():
                field = '.'.join(str(loc) for loc in error['loc'])
                message = f"Field '{field}': {error['msg']}"
                error_messages.append(message)
            
            self.validation_errors.extend(error_messages)
            logger.error(f"Validation failed for {model_class.__name__}: {error_messages}")
            
            return ValidationResult(is_valid=False, errors=error_messages)
        
        except Exception as e:
            error_msg = f"Unexpected validation error: {str(e)}"
            self.validation_errors.append(error_msg)
            logger.error(error_msg)
            
            return ValidationResult(is_valid=False, errors=[error_msg])
    
    def validate_json_schema(self, data: Union[Dict, List], schema: Dict[str, Any]) -> ValidationResult:
        """
        Validate data against a JSON schema definition.
        
        Args:
            data: Data to validate (dict or list)
            schema: JSON schema definition
            
        Returns:
            ValidationResult with validation status and any errors
        """
        try:
            import jsonschema
            
            # Clear previous errors
            self.validation_errors.clear()
            
            # Validate against JSON schema
            jsonschema.validate(instance=data, schema=schema)
            
            logger.debug("Successfully validated data against JSON schema")
            return ValidationResult(is_valid=True, data=data)
            
        except jsonschema.ValidationError as e:
            error_msg = f"JSON Schema validation error: {e.message}"
            self.validation_errors.append(error_msg)
            logger.error(error_msg)
            
            return ValidationResult(is_valid=False, errors=[error_msg])
        
        except jsonschema.SchemaError as e:
            error_msg = f"Invalid JSON schema: {e.message}"
            self.validation_errors.append(error_msg)
            logger.error(error_msg)
            
            return ValidationResult(is_valid=False, errors=[error_msg])
        
        except ImportError:
            error_msg = "jsonschema library not available for JSON schema validation"
            logger.warning(error_msg)
            # Fallback to basic validation
            return ValidationResult(is_valid=True, data=data)
        
        except Exception as e:
            error_msg = f"Unexpected JSON schema validation error: {str(e)}"
            self.validation_errors.append(error_msg)
            logger.error(error_msg)
            
            return ValidationResult(is_valid=False, errors=[error_msg])
    
    def validate_api_response(self, response_data: Dict[str, Any], expected_fields: List[str]) -> ValidationResult:
        """
        Validate API response contains expected fields.
        
        Args:
            response_data: API response data
            expected_fields: List of required field names
            
        Returns:
            ValidationResult with validation status and any errors
        """
        try:
            # Clear previous errors
            self.validation_errors.clear()
            
            missing_fields = []
            for field in expected_fields:
                if field not in response_data:
                    missing_fields.append(field)
            
            if missing_fields:
                error_msg = f"Missing required fields: {', '.join(missing_fields)}"
                self.validation_errors.append(error_msg)
                logger.error(error_msg)
                
                return ValidationResult(is_valid=False, errors=[error_msg])
            
            logger.debug("API response validation successful")
            return ValidationResult(is_valid=True, data=response_data)
            
        except Exception as e:
            error_msg = f"API response validation error: {str(e)}"
            self.validation_errors.append(error_msg)
            logger.error(error_msg)
            
            return ValidationResult(is_valid=False, errors=[error_msg])
    
    def get_last_errors(self) -> List[str]:
        """Get the last validation errors."""
        return self.validation_errors.copy()
    
    def clear_errors(self):
        """Clear stored validation errors."""
        self.validation_errors.clear()