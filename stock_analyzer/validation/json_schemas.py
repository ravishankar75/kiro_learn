"""
JSON schema definitions for API response validation.
"""

# Stock data schema for API responses
STOCK_API_SCHEMA = {
    "type": "object",
    "properties": {
        "symbol": {
            "type": "string",
            "minLength": 1,
            "maxLength": 20
        },
        "name": {
            "type": "string",
            "minLength": 1,
            "maxLength": 200
        },
        "current_price": {
            "type": "number",
            "minimum": 0,
            "exclusiveMinimum": True
        },
        "previous_close": {
            "type": "number",
            "minimum": 0,
            "exclusiveMinimum": True
        },
        "volume": {
            "type": "integer",
            "minimum": 0
        },
        "market_cap": {
            "type": ["number", "null"],
            "minimum": 0
        },
        "pe_ratio": {
            "type": ["number", "null"],
            "minimum": 0
        },
        "pb_ratio": {
            "type": ["number", "null"],
            "minimum": 0
        },
        "roe": {
            "type": ["number", "null"]
        },
        "dividend_yield": {
            "type": ["number", "null"],
            "minimum": 0,
            "maximum": 100
        },
        "timestamp": {
            "type": "string",
            "format": "date-time"
        }
    },
    "required": ["symbol", "name", "current_price", "previous_close", "volume"],
    "additionalProperties": True
}

# Technical indicators schema
TECHNICAL_INDICATORS_SCHEMA = {
    "type": "object",
    "properties": {
        "symbol": {
            "type": "string",
            "minLength": 1,
            "maxLength": 20
        },
        "rsi": {
            "type": ["number", "null"],
            "minimum": 0,
            "maximum": 100
        },
        "macd": {
            "type": ["number", "null"]
        },
        "moving_avg_20": {
            "type": ["number", "null"],
            "minimum": 0,
            "exclusiveMinimum": True
        },
        "moving_avg_50": {
            "type": ["number", "null"],
            "minimum": 0,
            "exclusiveMinimum": True
        },
        "support_level": {
            "type": ["number", "null"],
            "minimum": 0,
            "exclusiveMinimum": True
        },
        "resistance_level": {
            "type": ["number", "null"],
            "minimum": 0,
            "exclusiveMinimum": True
        },
        "signal": {
            "type": ["string", "null"],
            "enum": ["BUY", "SELL", "HOLD", None]
        }
    },
    "required": ["symbol"],
    "additionalProperties": True
}

# Corporate action schema
CORPORATE_ACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "symbol": {
            "type": "string",
            "minLength": 1,
            "maxLength": 20
        },
        "action_type": {
            "type": "string",
            "enum": ["DIVIDEND", "SPLIT", "BONUS"]
        },
        "record_date": {
            "type": "string",
            "format": "date"
        },
        "ex_date": {
            "type": "string",
            "format": "date"
        },
        "details": {
            "type": "object",
            "additionalProperties": True
        },
        "amount": {
            "type": ["number", "null"],
            "minimum": 0
        }
    },
    "required": ["symbol", "action_type", "record_date", "ex_date"],
    "additionalProperties": True
}

# Stock list API response schema
STOCK_LIST_API_SCHEMA = {
    "type": "object",
    "properties": {
        "data": {
            "type": "array",
            "items": STOCK_API_SCHEMA
        },
        "status": {
            "type": "string"
        },
        "message": {
            "type": "string"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time"
        }
    },
    "required": ["data"],
    "additionalProperties": True
}

# Generic API error response schema
API_ERROR_SCHEMA = {
    "type": "object",
    "properties": {
        "error": {
            "type": "string"
        },
        "message": {
            "type": "string"
        },
        "status_code": {
            "type": "integer"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time"
        }
    },
    "required": ["error"],
    "additionalProperties": True
}

# NSE API specific schemas
NSE_STOCK_QUOTE_SCHEMA = {
    "type": "object",
    "properties": {
        "symbol": {"type": "string"},
        "companyName": {"type": "string"},
        "lastPrice": {"type": "number"},
        "previousClose": {"type": "number"},
        "totalTradedVolume": {"type": "integer"},
        "marketCap": {"type": ["number", "null"]},
        "pe": {"type": ["number", "null"]},
        "pb": {"type": ["number", "null"]},
        "dividendYield": {"type": ["number", "null"]}
    },
    "required": ["symbol", "companyName", "lastPrice", "previousClose", "totalTradedVolume"],
    "additionalProperties": True
}

# Schema registry for easy access
SCHEMA_REGISTRY = {
    "stock": STOCK_API_SCHEMA,
    "technical_indicators": TECHNICAL_INDICATORS_SCHEMA,
    "corporate_action": CORPORATE_ACTION_SCHEMA,
    "stock_list": STOCK_LIST_API_SCHEMA,
    "api_error": API_ERROR_SCHEMA,
    "nse_quote": NSE_STOCK_QUOTE_SCHEMA
}


def get_schema(schema_name: str) -> dict:
    """
    Get schema by name from the registry.
    
    Args:
        schema_name: Name of the schema
        
    Returns:
        JSON schema dictionary
        
    Raises:
        KeyError: If schema name not found
    """
    if schema_name not in SCHEMA_REGISTRY:
        raise KeyError(f"Schema '{schema_name}' not found. Available schemas: {list(SCHEMA_REGISTRY.keys())}")
    
    return SCHEMA_REGISTRY[schema_name]


def validate_against_schema(data: dict, schema_name: str) -> bool:
    """
    Validate data against a named schema.
    
    Args:
        data: Data to validate
        schema_name: Name of the schema to validate against
        
    Returns:
        True if valid, False otherwise
    """
    try:
        import jsonschema
        schema = get_schema(schema_name)
        jsonschema.validate(instance=data, schema=schema)
        return True
    except (jsonschema.ValidationError, KeyError, ImportError):
        return False