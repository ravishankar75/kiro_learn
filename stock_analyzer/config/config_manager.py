"""
Configuration management module for the Stock Analyzer application.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, validator


class APIConfig(BaseModel):
    """API configuration settings."""
    base_url: str = "https://www.nseindia.com"
    timeout: int = Field(default=30, ge=1, le=300)
    max_retries: int = Field(default=3, ge=1, le=10)
    retry_delay: float = Field(default=1.0, ge=0.1, le=60.0)


class LoggingConfig(BaseModel):
    """Logging configuration settings."""
    level: str = Field(default="INFO")
    file: Optional[str] = "stock_analyzer.log"
    max_bytes: int = Field(default=10485760, ge=1024)  # 10MB
    backup_count: int = Field(default=5, ge=1, le=20)
    
    @validator('level')
    def validate_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'Log level must be one of: {valid_levels}')
        return v.upper()


class FilterConfig(BaseModel):
    """Filtering configuration settings."""
    min_price_change_threshold: float = Field(default=1.0, ge=0.0)
    min_volume_threshold: int = Field(default=100000, ge=0)
    volume_percentile: float = Field(default=90.0, ge=0.0, le=100.0)
    max_results: int = Field(default=50, ge=1, le=1000)


class AnalysisConfig(BaseModel):
    """Analysis configuration settings."""
    enable_fundamental: bool = True
    enable_technical: bool = True
    enable_corporate_actions: bool = True
    rsi_period: int = Field(default=14, ge=2, le=100)
    macd_fast: int = Field(default=12, ge=1, le=50)
    macd_slow: int = Field(default=26, ge=1, le=100)
    moving_avg_periods: list = Field(default=[20, 50])


class AppConfig(BaseModel):
    """Main application configuration."""
    api: APIConfig = APIConfig()
    logging: LoggingConfig = LoggingConfig()
    filters: FilterConfig = FilterConfig()
    analysis: AnalysisConfig = AnalysisConfig()


class ConfigManager:
    """Configuration manager for loading and validating application settings."""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "config.yaml"
        self.config_path = Path(self.config_file)
        self._config: Optional[AppConfig] = None
    
    def load_config(self) -> AppConfig:
        """
        Load configuration from file or create default configuration.
        
        Returns:
            Validated application configuration
        """
        if self._config is not None:
            return self._config
        
        config_data = {}
        
        # Load from file if it exists
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config_data = yaml.safe_load(f) or {}
            except Exception as e:
                raise ValueError(f"Error loading config file {self.config_path}: {e}")
        
        # Override with environment variables
        config_data = self._apply_env_overrides(config_data)
        
        # Validate and create config object
        try:
            self._config = AppConfig(**config_data)
        except Exception as e:
            raise ValueError(f"Configuration validation error: {e}")
        
        return self._config
    
    def save_default_config(self) -> None:
        """Save default configuration to file."""
        default_config = AppConfig()
        config_dict = default_config.dict()
        
        with open(self.config_path, 'w') as f:
            yaml.dump(config_dict, f, default_flow_style=False, indent=2)
    
    def _apply_env_overrides(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides to configuration."""
        env_mappings = {
            'STOCK_ANALYZER_LOG_LEVEL': ['logging', 'level'],
            'STOCK_ANALYZER_API_TIMEOUT': ['api', 'timeout'],
            'STOCK_ANALYZER_MAX_RETRIES': ['api', 'max_retries'],
            'STOCK_ANALYZER_MIN_VOLUME': ['filters', 'min_volume_threshold'],
        }
        
        for env_var, config_path in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                # Navigate to the nested config location
                current = config_data
                for key in config_path[:-1]:
                    if key not in current:
                        current[key] = {}
                    current = current[key]
                
                # Convert value to appropriate type
                final_key = config_path[-1]
                if final_key in ['timeout', 'max_retries', 'min_volume_threshold']:
                    current[final_key] = int(env_value)
                else:
                    current[final_key] = env_value
        
        return config_data
    
    def get_config(self) -> AppConfig:
        """Get the current configuration, loading it if necessary."""
        if self._config is None:
            return self.load_config()
        return self._config