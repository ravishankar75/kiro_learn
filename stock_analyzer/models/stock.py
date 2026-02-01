"""
Stock data model with Pydantic validation.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, validator
from decimal import Decimal


class Stock(BaseModel):
    """
    Represents individual stock data with price, volume, and metadata.
    """
    symbol: str = Field(..., min_length=1, max_length=20, description="Stock symbol")
    name: str = Field(..., min_length=1, max_length=200, description="Company name")
    current_price: float = Field(..., gt=0, description="Current stock price")
    previous_close: float = Field(..., gt=0, description="Previous closing price")
    volume: int = Field(..., ge=0, description="Trading volume")
    market_cap: Optional[float] = Field(None, ge=0, description="Market capitalization")
    pe_ratio: Optional[float] = Field(None, ge=0, description="Price-to-Earnings ratio")
    pb_ratio: Optional[float] = Field(None, ge=0, description="Price-to-Book ratio")
    roe: Optional[float] = Field(None, description="Return on Equity")
    dividend_yield: Optional[float] = Field(None, ge=0, le=100, description="Dividend yield percentage")
    timestamp: datetime = Field(default_factory=datetime.now, description="Data timestamp")

    @validator('symbol')
    def validate_symbol(cls, v):
        """Validate stock symbol format."""
        if not v or not v.strip():
            raise ValueError('Symbol cannot be empty')
        return v.strip().upper()

    @validator('name')
    def validate_name(cls, v):
        """Validate company name."""
        if not v or not v.strip():
            raise ValueError('Company name cannot be empty')
        return v.strip()

    @validator('current_price', 'previous_close')
    def validate_prices(cls, v):
        """Validate price values."""
        if v <= 0:
            raise ValueError('Price must be positive')
        return round(float(v), 2)

    @validator('pe_ratio', 'pb_ratio')
    def validate_ratios(cls, v):
        """Validate financial ratios."""
        if v is not None and v < 0:
            raise ValueError('Financial ratios cannot be negative')
        return v

    @validator('dividend_yield')
    def validate_dividend_yield(cls, v):
        """Validate dividend yield percentage."""
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Dividend yield must be between 0 and 100 percent')
        return v

    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        validate_assignment = True
        use_enum_values = True

    def price_change_percentage(self) -> float:
        """Calculate percentage price change."""
        if self.previous_close == 0:
            return 0.0
        return round(((self.current_price - self.previous_close) / self.previous_close) * 100, 2)

    def price_change_absolute(self) -> float:
        """Calculate absolute price change."""
        return round(self.current_price - self.previous_close, 2)