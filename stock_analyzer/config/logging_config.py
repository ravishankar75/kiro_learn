"""
Logging configuration module for the Stock Analyzer application.
"""

import logging
import logging.handlers
import os
from pathlib import Path
from typing import Optional


class LoggerConfig:
    """Centralized logging configuration and management."""
    
    def __init__(self):
        self.log_dir = Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        self._logger = None
    
    def setup_logging(
        self, 
        log_level: str = "INFO",
        log_file: Optional[str] = None,
        max_bytes: int = 10 * 1024 * 1024,  # 10MB
        backup_count: int = 5
    ) -> logging.Logger:
        """
        Set up logging configuration with file rotation.
        
        Args:
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional log file name (defaults to stock_analyzer.log)
            max_bytes: Maximum log file size before rotation
            backup_count: Number of backup files to keep
            
        Returns:
            Configured logger instance
        """
        if self._logger is not None:
            return self._logger
            
        # Convert string level to logging constant
        numeric_level = getattr(logging, log_level.upper(), logging.INFO)
        
        # Create logger
        logger = logging.getLogger("stock_analyzer")
        logger.setLevel(numeric_level)
        
        # Clear any existing handlers
        logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(numeric_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler with rotation
        if log_file is None:
            log_file = "stock_analyzer.log"
        
        log_path = self.log_dir / log_file
        file_handler = logging.handlers.RotatingFileHandler(
            log_path,
            maxBytes=max_bytes,
            backupCount=backup_count
        )
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        self._logger = logger
        logger.info(f"Logging initialized with level: {log_level}")
        
        return logger
    
    def get_logger(self) -> logging.Logger:
        """Get the configured logger instance."""
        if self._logger is None:
            return self.setup_logging()
        return self._logger