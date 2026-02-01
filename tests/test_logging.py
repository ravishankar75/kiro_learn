"""
Unit tests for logging initialization with different log levels.
"""

import pytest
import tempfile
import logging
from pathlib import Path
from unittest.mock import patch

from stock_analyzer.config.logging_config import LoggerConfig


class TestLoggingConfig:
    """Test cases for LoggerConfig functionality."""
    
    def test_setup_logging_default(self):
        """Test setting up logging with default parameters."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                logger = logger_config.setup_logging()
                
                assert logger.name == "stock_analyzer"
                assert logger.level == logging.INFO
                assert len(logger.handlers) == 2  # Console and file handlers
    
    def test_setup_logging_debug_level(self):
        """Test setting up logging with DEBUG level."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                logger = logger_config.setup_logging(log_level="DEBUG")
                
                assert logger.level == logging.DEBUG
                
                # Check that handlers have correct level
                for handler in logger.handlers:
                    assert handler.level == logging.DEBUG
    
    def test_setup_logging_error_level(self):
        """Test setting up logging with ERROR level."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                logger = logger_config.setup_logging(log_level="ERROR")
                
                assert logger.level == logging.ERROR
    
    def test_setup_logging_custom_file(self):
        """Test setting up logging with custom log file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                custom_file = "custom_test.log"
                logger = logger_config.setup_logging(log_file=custom_file)
                
                # Check that file handler uses custom file
                file_handlers = [h for h in logger.handlers 
                               if isinstance(h, logging.handlers.RotatingFileHandler)]
                assert len(file_handlers) == 1
                
                expected_path = Path(temp_dir) / custom_file
                assert str(file_handlers[0].baseFilename) == str(expected_path)
    
    def test_setup_logging_rotation_parameters(self):
        """Test setting up logging with custom rotation parameters."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                logger = logger_config.setup_logging(
                    max_bytes=5000000,  # 5MB
                    backup_count=10
                )
                
                # Check file handler rotation settings
                file_handlers = [h for h in logger.handlers 
                               if isinstance(h, logging.handlers.RotatingFileHandler)]
                assert len(file_handlers) == 1
                
                file_handler = file_handlers[0]
                assert file_handler.maxBytes == 5000000
                assert file_handler.backupCount == 10
    
    def test_get_logger_singleton(self):
        """Test that get_logger returns the same instance."""
        logger_config = LoggerConfig()
        
        # First call should create logger
        logger1 = logger_config.get_logger()
        
        # Second call should return same instance
        logger2 = logger_config.get_logger()
        
        assert logger1 is logger2
    
    def test_setup_logging_singleton(self):
        """Test that setup_logging returns the same instance when called multiple times."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                
                logger1 = logger_config.setup_logging(log_level="INFO")
                logger2 = logger_config.setup_logging(log_level="DEBUG")  # Different params
                
                # Should return same instance, ignoring new parameters
                assert logger1 is logger2
                assert logger1.level == logging.INFO  # Original level preserved
    
    def test_log_directory_creation(self):
        """Test that log directory is created if it doesn't exist."""
        with tempfile.TemporaryDirectory() as temp_dir:
            log_dir = Path(temp_dir) / "custom_logs"
            assert not log_dir.exists()
            
            with patch.object(LoggerConfig, 'log_dir', log_dir):
                logger_config = LoggerConfig()
                logger_config.setup_logging()
                
                assert log_dir.exists()
                assert log_dir.is_dir()
    
    def test_invalid_log_level(self):
        """Test handling of invalid log level."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                
                # Invalid log level should default to INFO
                logger = logger_config.setup_logging(log_level="INVALID")
                assert logger.level == logging.INFO
    
    def test_formatter_configuration(self):
        """Test that log formatter is configured correctly."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                logger = logger_config.setup_logging()
                
                # Check that all handlers have the expected formatter
                expected_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                
                for handler in logger.handlers:
                    formatter = handler.formatter
                    assert formatter is not None
                    assert formatter._fmt == expected_format
                    assert formatter.datefmt == '%Y-%m-%d %H:%M:%S'
    
    def test_handler_types(self):
        """Test that correct handler types are created."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(LoggerConfig, 'log_dir', Path(temp_dir)):
                logger_config = LoggerConfig()
                logger = logger_config.setup_logging()
                
                handler_types = [type(h).__name__ for h in logger.handlers]
                
                assert "StreamHandler" in handler_types  # Console handler
                assert "RotatingFileHandler" in handler_types  # File handler
                assert len(handler_types) == 2