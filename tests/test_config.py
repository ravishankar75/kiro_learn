"""
Unit tests for configuration loading and validation.
"""

import pytest
import tempfile
import os
import yaml
from pathlib import Path
from unittest.mock import patch

from stock_analyzer.config.config_manager import ConfigManager, AppConfig, APIConfig, LoggingConfig


class TestConfigManager:
    """Test cases for ConfigManager functionality."""
    
    def test_load_default_config(self):
        """Test loading default configuration when no file exists."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "nonexistent.yaml"
            manager = ConfigManager(str(config_file))
            
            config = manager.load_config()
            
            assert isinstance(config, AppConfig)
            assert config.api.base_url == "https://www.nseindia.com"
            assert config.api.timeout == 30
            assert config.logging.level == "INFO"
            assert config.filters.min_price_change_threshold == 1.0
    
    def test_load_config_from_file(self):
        """Test loading configuration from YAML file."""
        config_data = {
            'api': {
                'base_url': 'https://custom.api.com',
                'timeout': 60,
                'max_retries': 5
            },
            'logging': {
                'level': 'DEBUG',
                'file': 'custom.log'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            config = manager.load_config()
            
            assert config.api.base_url == 'https://custom.api.com'
            assert config.api.timeout == 60
            assert config.api.max_retries == 5
            assert config.logging.level == 'DEBUG'
            assert config.logging.file == 'custom.log'
        finally:
            os.unlink(temp_file)
    
    def test_config_validation_error(self):
        """Test configuration validation with invalid data."""
        invalid_config = {
            'api': {
                'timeout': -1,  # Invalid: must be >= 1
            },
            'logging': {
                'level': 'INVALID_LEVEL'  # Invalid log level
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_config, f)
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            with pytest.raises(ValueError, match="Configuration validation error"):
                manager.load_config()
        finally:
            os.unlink(temp_file)
    
    def test_environment_variable_overrides(self):
        """Test configuration overrides from environment variables."""
        with patch.dict(os.environ, {
            'STOCK_ANALYZER_LOG_LEVEL': 'ERROR',
            'STOCK_ANALYZER_API_TIMEOUT': '120',
            'STOCK_ANALYZER_MAX_RETRIES': '7'
        }):
            with tempfile.TemporaryDirectory() as temp_dir:
                config_file = Path(temp_dir) / "test.yaml"
                manager = ConfigManager(str(config_file))
                
                config = manager.load_config()
                
                assert config.logging.level == 'ERROR'
                assert config.api.timeout == 120
                assert config.api.max_retries == 7
    
    def test_save_default_config(self):
        """Test saving default configuration to file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "saved_config.yaml"
            manager = ConfigManager(str(config_file))
            
            manager.save_default_config()
            
            assert config_file.exists()
            
            # Load the saved config and verify it's valid
            with open(config_file, 'r') as f:
                saved_data = yaml.safe_load(f)
            
            assert 'api' in saved_data
            assert 'logging' in saved_data
            assert 'filters' in saved_data
            assert 'analysis' in saved_data
    
    def test_get_config_caching(self):
        """Test that get_config returns the same instance when called multiple times."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_file = Path(temp_dir) / "test.yaml"
            manager = ConfigManager(str(config_file))
            
            config1 = manager.get_config()
            config2 = manager.get_config()
            
            assert config1 is config2  # Same instance
    
    def test_invalid_yaml_file(self):
        """Test handling of invalid YAML file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("invalid: yaml: content: [")  # Invalid YAML
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            with pytest.raises(ValueError, match="Error loading config file"):
                manager.load_config()
        finally:
            os.unlink(temp_file)


class TestConfigModels:
    """Test cases for configuration model validation."""
    
    def test_api_config_validation(self):
        """Test APIConfig validation."""
        # Valid config
        valid_config = APIConfig(
            base_url="https://api.example.com",
            timeout=30,
            max_retries=3,
            retry_delay=1.5
        )
        assert valid_config.timeout == 30
        assert valid_config.max_retries == 3
        
        # Invalid timeout (too low)
        with pytest.raises(ValueError):
            APIConfig(timeout=0)
        
        # Invalid max_retries (too high)
        with pytest.raises(ValueError):
            APIConfig(max_retries=15)
    
    def test_logging_config_validation(self):
        """Test LoggingConfig validation."""
        # Valid config
        valid_config = LoggingConfig(level="DEBUG", max_bytes=1024)
        assert valid_config.level == "DEBUG"
        assert valid_config.max_bytes == 1024
        
        # Invalid log level
        with pytest.raises(ValueError, match="Log level must be one of"):
            LoggingConfig(level="INVALID")
        
        # Test case insensitive log level
        config = LoggingConfig(level="debug")
        assert config.level == "DEBUG"
    
    def test_filter_config_validation(self):
        """Test FilterConfig validation."""
        from stock_analyzer.config.config_manager import FilterConfig
        
        # Valid config
        valid_config = FilterConfig(
            min_price_change_threshold=2.5,
            volume_percentile=95.0,
            max_results=100
        )
        assert valid_config.min_price_change_threshold == 2.5
        assert valid_config.volume_percentile == 95.0
        
        # Invalid volume percentile (too high)
        with pytest.raises(ValueError):
            FilterConfig(volume_percentile=150.0)
        
        # Invalid max_results (too low)
        with pytest.raises(ValueError):
            FilterConfig(max_results=0)