"""
Main entry point for the Indian Stock Analyzer application.
"""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from stock_analyzer.config.config_manager import ConfigManager
from stock_analyzer.config.logging_config import LoggerConfig


def main():
    """Main application entry point."""
    try:
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.load_config()
        
        # Setup logging
        logger_config = LoggerConfig()
        logger = logger_config.setup_logging(
            log_level=config.logging.level,
            log_file=config.logging.file,
            max_bytes=config.logging.max_bytes,
            backup_count=config.logging.backup_count
        )
        
        logger.info("Stock Analyzer application starting...")
        logger.info(f"Configuration loaded successfully")
        logger.info(f"API base URL: {config.api.base_url}")
        logger.info(f"Logging level: {config.logging.level}")
        
        # TODO: Initialize and run the main application logic
        logger.info("Application setup completed successfully")
        
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()