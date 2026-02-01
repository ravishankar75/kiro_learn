# Indian Stock Analyzer

A comprehensive Python application for analyzing Indian stock market data from the National Stock Exchange (NSE).

## Project Structure

```
indian-stock-analyzer/
├── stock_analyzer/           # Main application package
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── api/                 # API client modules
│   ├── models/              # Data models and schemas
│   ├── analysis/            # Analysis engines (fundamental, technical)
│   ├── validation/          # Data validation and sanitization
│   └── config/              # Configuration management
│       ├── config_manager.py
│       └── logging_config.py
├── tests/                   # Unit and property-based tests
├── logs/                    # Log files (created automatically)
├── config.yaml              # Application configuration
├── requirements.txt         # Python dependencies
├── setup.py                 # Package setup
├── pyproject.toml          # Modern Python project configuration
└── run_tests.py            # Test runner script
```

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the package in development mode:
```bash
pip install -e .
```

## Configuration

The application uses a YAML configuration file (`config.yaml`) for settings. You can also override settings using environment variables:

- `STOCK_ANALYZER_LOG_LEVEL`: Set logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `STOCK_ANALYZER_API_TIMEOUT`: Set API timeout in seconds
- `STOCK_ANALYZER_MAX_RETRIES`: Set maximum API retry attempts

## Running Tests

Run all tests:
```bash
python run_tests.py
```

Or use pytest directly:
```bash
pytest tests/ -v
```

## Usage

Run the application:
```bash
python -m stock_analyzer.main
```

## Features

- **Data Retrieval**: Fetch stock data from Indian stock exchange APIs
- **Filtering**: Identify top gainers, losers, and high-volume stocks
- **Fundamental Analysis**: Calculate P/E, P/B, ROE ratios
- **Technical Analysis**: Compute RSI, MACD, moving averages
- **Corporate Actions**: Track dividends, splits, and bonus issues
- **Comprehensive Logging**: Configurable logging with file rotation
- **Schema Validation**: Robust data validation and error handling