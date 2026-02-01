"""
Technical indicators data model with Pydantic validation.
"""
from typing import Optional
from pydantic import BaseModel, Field, validator
from enum import Enum


class SignalType(str, Enum):
    """Trading signal types."""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class TechnicalIndicators(BaseModel):
    """
    Represents technical indicators for a stock.
    """
    symbol: str = Field(..., min_length=1, max_length=20, description="Stock symbol")
    rsi: Optional[float] = Field(None, ge=0, le=100, description="Relative Strength Index")
    macd: Optional[float] = Field(None, description="MACD indicator value")
    moving_avg_20: Optional[float] = Field(None, gt=0, description="20-day moving average")
    moving_avg_50: Optional[float] = Field(None, gt=0, description="50-day moving average")
    support_level: Optional[float] = Field(None, gt=0, description="Support price level")
    resistance_level: Optional[float] = Field(None, gt=0, description="Resistance price level")
    signal: Optional[SignalType] = Field(None, description="Trading signal")

    @validator('symbol')
    def validate_symbol(cls, v):
        """Validate stock symbol format."""
        if not v or not v.strip():
            raise ValueError('Symbol cannot be empty')
        return v.strip().upper()

    @validator('rsi')
    def validate_rsi(cls, v):
        """Validate RSI range."""
        if v is not None and (v < 0 or v > 100):
            raise ValueError('RSI must be between 0 and 100')
        return v

    @validator('moving_avg_20', 'moving_avg_50', 'support_level', 'resistance_level')
    def validate_positive_values(cls, v):
        """Validate that price-related values are positive."""
        if v is not None and v <= 0:
            raise ValueError('Price-related values must be positive')
        return v

    @validator('resistance_level')
    def validate_resistance_vs_support(cls, v, values):
        """Validate that resistance level is higher than support level."""
        if v is not None and 'support_level' in values and values['support_level'] is not None:
            if v <= values['support_level']:
                raise ValueError('Resistance level must be higher than support level')
        return v

    class Config:
        """Pydantic configuration."""
        validate_assignment = True
        use_enum_values = True

    def is_oversold(self) -> bool:
        """Check if stock is oversold based on RSI."""
        return self.rsi is not None and self.rsi < 30

    def is_overbought(self) -> bool:
        """Check if stock is overbought based on RSI."""
        return self.rsi is not None and self.rsi > 70

    def has_bullish_signal(self) -> bool:
        """Check if indicators suggest bullish trend."""
        conditions = []
        
        if self.rsi is not None:
            conditions.append(self.rsi < 30)  # Oversold, potential reversal
        
        if self.moving_avg_20 is not None and self.moving_avg_50 is not None:
            conditions.append(self.moving_avg_20 > self.moving_avg_50)  # Golden cross
        
        return any(conditions) if conditions else False