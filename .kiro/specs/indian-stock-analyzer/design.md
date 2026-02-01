# Design Document - Indian Stock Analyzer

## Overview

The Indian Stock Analyzer is a Python application that provides comprehensive stock market analysis for the Indian stock exchange. The system integrates with freely available APIs to retrieve real-time and historical data, performs filtering operations to identify market trends, and conducts both fundamental and technical analysis to support investment decisions.

The application follows a modular architecture with clear separation of concerns: data acquisition, validation, processing, analysis, and reporting. It emphasizes reliability through comprehensive logging, robust error handling, and schema validation.

## Architecture

The system follows a layered architecture pattern:

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                       │
│  (CLI Interface, Reports, Logging Output)                   │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                    Business Logic Layer                     │
│  (Analysis Engine, Filters, Calculators)                    │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                    Data Processing Layer                    │
│  (Schema Validation, Data Transformation)                   │
└─────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────┐
│                    Data Access Layer                        │
│  (API Clients, Data Repositories)                           │
└─────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. API Client Module
- **NSEDataClient**: Handles connections to NSE (National Stock Exchange) APIs
- **DataRetriever**: Manages API requests with retry logic and rate limiting
- **ResponseParser**: Parses API responses into standardized data structures

### 2. Data Validation Module
- **SchemaValidator**: Validates incoming data against predefined JSON schemas
- **DataSanitizer**: Cleans and normalizes data formats
- **ConfigValidator**: Validates user configuration parameters

### 3. Analysis Engine Module
- **FundamentalAnalyzer**: Calculates P/E, P/B, ROE, and other fundamental ratios
- **TechnicalAnalyzer**: Computes technical indicators (RSI, MACD, Moving Averages)
- **FilterEngine**: Applies filters for gainers, losers, and volume criteria
- **CorporateActionProcessor**: Handles dividend, split, and bonus information

### 4. Data Models Module
- **Stock**: Represents individual stock data with price, volume, and metadata
- **TradingData**: Contains daily trading information for multiple stocks
- **AnalysisResult**: Stores computed analysis results and recommendations
- **CorporateAction**: Represents corporate action events and dates

### 5. Logging and Configuration Module
- **Logger**: Centralized logging with configurable levels and rotation
- **ConfigManager**: Manages application configuration and user preferences
- **ErrorHandler**: Standardized error handling and reporting

## Data Models

### Stock Data Model
```python
@dataclass
class Stock:
    symbol: str
    name: str
    current_price: float
    previous_close: float
    volume: int
    market_cap: Optional[float]
    pe_ratio: Optional[float]
    pb_ratio: Optional[float]
    roe: Optional[float]
    dividend_yield: Optional[float]
    timestamp: datetime
```

### Technical Indicators Model
```python
@dataclass
class TechnicalIndicators:
    symbol: str
    rsi: Optional[float]
    macd: Optional[float]
    moving_avg_20: Optional[float]
    moving_avg_50: Optional[float]
    support_level: Optional[float]
    resistance_level: Optional[float]
    signal: Optional[str]  # 'BUY', 'SELL', 'HOLD'
```

### Corporate Action Model
```python
@dataclass
class CorporateAction:
    symbol: str
    action_type: str  # 'DIVIDEND', 'SPLIT', 'BONUS'
    record_date: date
    ex_date: date
    details: Dict[str, Any]
    amount: Optional[float]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*
Property 1: API Connection Reliability
*For any* valid API configuration, connection attempts should either succeed or fail with appropriate error handling and retry logic
**Validates: Requirements 1.1, 1.3**

Property 2: Data Validation Consistency
*For any* incoming data structure, the schema validator should correctly accept valid data and reject invalid data with detailed error messages
**Validates: Requirements 1.2, 1.5, 8.1, 8.2**

Property 3: Data Storage Integrity
*For any* successfully retrieved trade data, the storage mechanism should preserve all data fields in the expected structured format
**Validates: Requirements 1.4**

Property 4: Price Change Calculation Accuracy
*For any* stock with current and previous price data, the percentage price change calculation should be mathematically correct
**Validates: Requirements 2.1**

Property 5: Gainer/Loser Filtering Correctness
*For any* set of stocks with price changes, the filtering mechanism should correctly identify the highest gainers and losers based on percentage changes
**Validates: Requirements 2.2, 2.3**

Property 6: Threshold Filtering Consistency
*For any* configured threshold value and stock dataset, only stocks meeting or exceeding the threshold should be included in filtered results
**Validates: Requirements 2.5, 3.2, 3.5**

Property 7: Volume Analysis Completeness
*For any* stock dataset with volume information, volume metrics should be calculated for all stocks with available data
**Validates: Requirements 3.1**

Property 8: Missing Data Handling
*For any* dataset with missing volume or fundamental data, stocks with missing data should be appropriately excluded or marked as unavailable
**Validates: Requirements 3.3, 4.2, 7.5**

Property 9: Display Format Completeness
*For any* analysis result, the display output should contain all required fields specified for that analysis type
**Validates: Requirements 2.4, 3.4, 4.3, 6.4, 7.2, 7.4**

Property 10: Fundamental Ratio Calculation Accuracy
*For any* stock with complete fundamental data, all financial ratios (P/E, P/B, ROE) should be calculated using correct mathematical formulas
**Validates: Requirements 4.1**

Property 11: Technical Indicator Calculation Consistency
*For any* stock with sufficient historical price data, all technical indicators (RSI, MACD, Moving Averages) should be calculated using standard algorithms
**Validates: Requirements 6.1, 6.2**

Property 12: Signal Generation Logic
*For any* stock with calculated technical indicators, trading signals should be generated based on predefined indicator thresholds and conditions
**Validates: Requirements 6.3**

Property 13: Multi-timeframe Analysis Consistency
*For any* configured set of timeframes, technical indicators should be calculated independently for each timeframe using appropriate data windows
**Validates: Requirements 6.5**

Property 14: Corporate Action Data Completeness
*For any* stock with available corporate action information, all action types (dividends, splits, bonus) should be retrieved and processed
**Validates: Requirements 7.1**

Property 15: Dividend Yield Calculation Accuracy
*For any* stock with dividend information, the dividend yield calculation should use the correct formula (annual dividend / current price)
**Validates: Requirements 7.3**

Property 16: Logging Consistency
*For any* system operation (API calls, errors, processing completion), appropriate log entries should be created with required details and timestamps
**Validates: Requirements 5.2, 5.3, 5.4**

Property 17: Configuration Validation Robustness
*For any* user configuration input, the validation system should correctly identify valid configurations and reject invalid ones with specific error details
**Validates: Requirements 8.3**

Property 18: Type Conversion Reliability
*For any* data with incorrect types, the system should either successfully convert to the expected type or reject the data with appropriate error handling
**Validates: Requirements 8.4**

Property 19: Default Value Handling
*For any* data structure with missing optional fields, the system should apply appropriate default values and continue processing without errors
**Validates: Requirements 8.5**

## Error Handling

The application implements a comprehensive error handling strategy:

### API Error Handling
- **Connection Failures**: Automatic retry with exponential backoff (max 3 attempts)
- **Rate Limiting**: Respect API rate limits with appropriate delays
- **Invalid Responses**: Schema validation with detailed error logging
- **Timeout Handling**: Configurable timeout values with graceful degradation

### Data Processing Errors
- **Missing Data**: Continue processing with appropriate defaults or exclusions
- **Invalid Data Types**: Attempt conversion or reject with detailed logging
- **Calculation Errors**: Handle division by zero and invalid mathematical operations
- **Memory Issues**: Implement data streaming for large datasets

### Configuration Errors
- **Invalid Parameters**: Validate all configuration values at startup
- **Missing Files**: Provide clear error messages for missing configuration files
- **Permission Issues**: Handle file system permission errors gracefully

## Testing Strategy

The application employs a dual testing approach combining unit tests and property-based tests:

### Unit Testing Approach
- **Component Testing**: Test individual modules and functions with specific examples
- **Integration Testing**: Verify interactions between components
- **Edge Case Testing**: Test boundary conditions and error scenarios
- **Mock Testing**: Use mocks for external API dependencies during testing

### Property-Based Testing Approach
- **Testing Framework**: Use Hypothesis library for Python property-based testing
- **Test Configuration**: Run minimum 100 iterations per property test
- **Generator Strategy**: Create smart generators that produce realistic stock market data
- **Property Validation**: Each correctness property implemented as a single property-based test

### Testing Requirements
- Each property-based test must be tagged with format: '**Feature: indian-stock-analyzer, Property {number}: {property_text}**'
- Each property-based test must reference the corresponding correctness property from this design document
- Unit tests focus on specific examples and integration points
- Property tests verify universal behaviors across all valid inputs
- Both test types are complementary and provide comprehensive coverage

### Test Data Strategy
- **Realistic Generators**: Create generators that produce valid stock market data ranges
- **Edge Case Coverage**: Include boundary values, missing data, and error conditions
- **Performance Testing**: Validate system performance with large datasets
- **API Mocking**: Mock external API responses for consistent testing

## Implementation Notes

### API Selection
The application will primarily use:
- **NSE India API**: For real-time stock data and corporate actions
- **Yahoo Finance API**: As backup data source for historical data
- **Alpha Vantage**: For additional fundamental data if needed

### Performance Considerations
- **Async Processing**: Use asyncio for concurrent API calls
- **Data Caching**: Implement caching for frequently accessed data
- **Memory Management**: Stream large datasets to avoid memory issues
- **Rate Limiting**: Respect API rate limits to avoid blocking

### Configuration Management
- **YAML Configuration**: Use YAML files for user-configurable parameters
- **Environment Variables**: Support environment variable overrides
- **Validation**: Validate all configuration at application startup
- **Documentation**: Provide clear documentation for all configuration options