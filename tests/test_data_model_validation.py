"""
Property-based tests for data model validation.

**Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
**Validates: Requirements 1.2, 1.5, 8.1, 8.2**
"""
import pytest
from datetime import datetime, date
from hypothesis import given, strategies as st, assume
from pydantic import ValidationError

from stock_analyzer.models import Stock, TechnicalIndicators, CorporateAction, SignalType, ActionType
from stock_analyzer.validation import SchemaValidator, ValidationResult


class TestDataModelValidation:
    """Property-based tests for data model validation consistency."""

    @given(
        symbol=st.text(min_size=1, max_size=20).filter(lambda x: x.strip()),
        name=st.text(min_size=1, max_size=200).filter(lambda x: x.strip()),
        current_price=st.floats(min_value=0.01, max_value=100000, allow_nan=False, allow_infinity=False),
        previous_close=st.floats(min_value=0.01, max_value=100000, allow_nan=False, allow_infinity=False),
        volume=st.integers(min_value=0, max_value=10**12),
        market_cap=st.one_of(st.none(), st.floats(min_value=0, max_value=10**15, allow_nan=False, allow_infinity=False)),
        pe_ratio=st.one_of(st.none(), st.floats(min_value=0, max_value=1000, allow_nan=False, allow_infinity=False)),
        pb_ratio=st.one_of(st.none(), st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False)),
        roe=st.one_of(st.none(), st.floats(min_value=-100, max_value=100, allow_nan=False, allow_infinity=False)),
        dividend_yield=st.one_of(st.none(), st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False))
    )
    def test_stock_model_validation_consistency(self, symbol, name, current_price, previous_close, volume, 
                                              market_cap, pe_ratio, pb_ratio, roe, dividend_yield):
        """
        Property: For any valid stock data, the Stock model should accept the data and validate consistently.
        **Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
        **Validates: Requirements 1.2, 1.5, 8.1, 8.2**
        """
        # Create stock data
        stock_data = {
            'symbol': symbol,
            'name': name,
            'current_price': current_price,
            'previous_close': previous_close,
            'volume': volume,
            'market_cap': market_cap,
            'pe_ratio': pe_ratio,
            'pb_ratio': pb_ratio,
            'roe': roe,
            'dividend_yield': dividend_yield
        }
        
        # The model should accept valid data
        stock = Stock(**stock_data)
        
        # Validate that the data was stored correctly
        assert stock.symbol == symbol.strip().upper()
        assert stock.name == name.strip()
        assert stock.current_price == round(float(current_price), 2)
        assert stock.previous_close == round(float(previous_close), 2)
        assert stock.volume == volume
        assert stock.market_cap == market_cap
        assert stock.pe_ratio == pe_ratio
        assert stock.pb_ratio == pb_ratio
        assert stock.roe == roe
        assert stock.dividend_yield == dividend_yield
        assert isinstance(stock.timestamp, datetime)

    @given(
        symbol=st.text(min_size=1, max_size=20).filter(lambda x: x.strip()),
        rsi=st.one_of(st.none(), st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False)),
        macd=st.one_of(st.none(), st.floats(min_value=-1000, max_value=1000, allow_nan=False, allow_infinity=False)),
        moving_avg_20=st.one_of(st.none(), st.floats(min_value=0.01, max_value=100000, allow_nan=False, allow_infinity=False)),
        moving_avg_50=st.one_of(st.none(), st.floats(min_value=0.01, max_value=100000, allow_nan=False, allow_infinity=False)),
        support_level=st.one_of(st.none(), st.floats(min_value=0.01, max_value=100000, allow_nan=False, allow_infinity=False)),
        resistance_level=st.one_of(st.none(), st.floats(min_value=0.01, max_value=100000, allow_nan=False, allow_infinity=False)),
        signal=st.one_of(st.none(), st.sampled_from([SignalType.BUY, SignalType.SELL, SignalType.HOLD]))
    )
    def test_technical_indicators_validation_consistency(self, symbol, rsi, macd, moving_avg_20, 
                                                       moving_avg_50, support_level, resistance_level, signal):
        """
        Property: For any valid technical indicators data, the TechnicalIndicators model should validate consistently.
        **Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
        **Validates: Requirements 1.2, 1.5, 8.1, 8.2**
        """
        # Ensure resistance is higher than support if both are present
        if support_level is not None and resistance_level is not None:
            assume(resistance_level > support_level)
        
        indicators_data = {
            'symbol': symbol,
            'rsi': rsi,
            'macd': macd,
            'moving_avg_20': moving_avg_20,
            'moving_avg_50': moving_avg_50,
            'support_level': support_level,
            'resistance_level': resistance_level,
            'signal': signal
        }
        
        # The model should accept valid data
        indicators = TechnicalIndicators(**indicators_data)
        
        # Validate that the data was stored correctly
        assert indicators.symbol == symbol.strip().upper()
        assert indicators.rsi == rsi
        assert indicators.macd == macd
        assert indicators.moving_avg_20 == moving_avg_20
        assert indicators.moving_avg_50 == moving_avg_50
        assert indicators.support_level == support_level
        assert indicators.resistance_level == resistance_level
        assert indicators.signal == signal

    @given(
        symbol=st.text(min_size=1, max_size=20).filter(lambda x: x.strip()),
        action_type=st.sampled_from([ActionType.DIVIDEND, ActionType.SPLIT, ActionType.BONUS]),
        record_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        ex_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31)),
        details=st.dictionaries(st.text(min_size=1, max_size=20), st.text(min_size=1, max_size=100)),
        amount=st.one_of(st.none(), st.floats(min_value=0, max_value=10000, allow_nan=False, allow_infinity=False))
    )
    def test_corporate_action_validation_consistency(self, symbol, action_type, record_date, ex_date, details, amount):
        """
        Property: For any valid corporate action data, the CorporateAction model should validate consistently.
        **Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
        **Validates: Requirements 1.2, 1.5, 8.1, 8.2**
        """
        # Ensure ex_date is not after record_date
        assume(ex_date <= record_date)
        
        # For dividend actions, amount should be provided
        if action_type == ActionType.DIVIDEND:
            assume(amount is not None)
        
        action_data = {
            'symbol': symbol,
            'action_type': action_type,
            'record_date': record_date,
            'ex_date': ex_date,
            'details': details,
            'amount': amount
        }
        
        # The model should accept valid data
        action = CorporateAction(**action_data)
        
        # Validate that the data was stored correctly
        assert action.symbol == symbol.strip().upper()
        assert action.action_type == action_type
        assert action.record_date == record_date
        assert action.ex_date == ex_date
        assert action.details == details
        assert action.amount == amount

    @given(
        invalid_price=st.one_of(
            st.floats(max_value=0, allow_nan=False, allow_infinity=False),
            st.floats(allow_nan=True, allow_infinity=True).filter(lambda x: x != x or x == float('inf') or x == float('-inf'))
        )
    )
    def test_stock_model_rejects_invalid_prices(self, invalid_price):
        """
        Property: For any invalid price data, the Stock model should reject the data with validation errors.
        **Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
        **Validates: Requirements 1.2, 1.5, 8.1, 8.2**
        """
        stock_data = {
            'symbol': 'TEST',
            'name': 'Test Company',
            'current_price': invalid_price,
            'previous_close': 100.0,
            'volume': 1000
        }
        
        # The model should reject invalid data
        with pytest.raises(ValidationError):
            Stock(**stock_data)

    @given(
        invalid_rsi=st.floats().filter(lambda x: x < 0 or x > 100 or x != x or x == float('inf') or x == float('-inf'))
    )
    def test_technical_indicators_rejects_invalid_rsi(self, invalid_rsi):
        """
        Property: For any invalid RSI value, the TechnicalIndicators model should reject the data.
        **Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
        **Validates: Requirements 1.2, 1.5, 8.1, 8.2**
        """
        indicators_data = {
            'symbol': 'TEST',
            'rsi': invalid_rsi
        }
        
        # The model should reject invalid RSI values
        with pytest.raises(ValidationError):
            TechnicalIndicators(**indicators_data)

    def test_schema_validator_consistency(self):
        """
        Property: The SchemaValidator should consistently validate data structures.
        **Feature: indian-stock-analyzer, Property 2: Data Validation Consistency**
        **Validates: Requirements 1.2, 1.5, 8.1, 8.2**
        """
        validator = SchemaValidator()
        
        # Valid stock data should pass validation
        valid_stock_data = {
            'symbol': 'RELIANCE',
            'name': 'Reliance Industries Limited',
            'current_price': 2500.50,
            'previous_close': 2480.25,
            'volume': 1000000
        }
        
        result = validator.validate_model(valid_stock_data, Stock)
        assert result.is_valid
        assert isinstance(result.data, Stock)
        assert len(result.errors) == 0
        
        # Invalid stock data should fail validation
        invalid_stock_data = {
            'symbol': '',  # Empty symbol should fail
            'name': 'Test Company',
            'current_price': -100,  # Negative price should fail
            'previous_close': 100,
            'volume': 1000
        }
        
        result = validator.validate_model(invalid_stock_data, Stock)
        assert not result.is_valid
        assert result.data is None
        assert len(result.errors) > 0