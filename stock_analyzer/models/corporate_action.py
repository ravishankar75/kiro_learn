"""
Corporate action data model with Pydantic validation.
"""
from datetime import date
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, validator
from enum import Enum


class ActionType(str, Enum):
    """Corporate action types."""
    DIVIDEND = "DIVIDEND"
    SPLIT = "SPLIT"
    BONUS = "BONUS"


class CorporateAction(BaseModel):
    """
    Represents corporate action events and dates.
    """
    symbol: str = Field(..., min_length=1, max_length=20, description="Stock symbol")
    action_type: ActionType = Field(..., description="Type of corporate action")
    record_date: date = Field(..., description="Record date for the action")
    ex_date: date = Field(..., description="Ex-date for the action")
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional action details")
    amount: Optional[float] = Field(None, ge=0, description="Amount (for dividends)")

    @validator('symbol')
    def validate_symbol(cls, v):
        """Validate stock symbol format."""
        if not v or not v.strip():
            raise ValueError('Symbol cannot be empty')
        return v.strip().upper()

    @validator('ex_date')
    def validate_ex_date(cls, v, values):
        """Validate that ex-date is not before record date."""
        if 'record_date' in values and values['record_date'] is not None:
            if v > values['record_date']:
                raise ValueError('Ex-date cannot be after record date')
        return v

    @validator('amount')
    def validate_amount(cls, v, values):
        """Validate amount based on action type."""
        if 'action_type' in values:
            action_type = values['action_type']
            if action_type == ActionType.DIVIDEND and v is None:
                raise ValueError('Dividend actions must have an amount')
            if v is not None and v < 0:
                raise ValueError('Amount cannot be negative')
        return v

    @validator('details')
    def validate_details(cls, v):
        """Validate details dictionary."""
        if not isinstance(v, dict):
            raise ValueError('Details must be a dictionary')
        return v

    class Config:
        """Pydantic configuration."""
        json_encoders = {
            date: lambda v: v.isoformat()
        }
        validate_assignment = True
        use_enum_values = True

    def is_upcoming(self) -> bool:
        """Check if the corporate action is upcoming."""
        today = date.today()
        return self.ex_date >= today

    def days_until_ex_date(self) -> int:
        """Calculate days until ex-date."""
        today = date.today()
        return (self.ex_date - today).days

    def get_dividend_yield(self, current_price: float) -> Optional[float]:
        """Calculate dividend yield if this is a dividend action."""
        if self.action_type == ActionType.DIVIDEND and self.amount is not None and current_price > 0:
            return round((self.amount / current_price) * 100, 2)
        return None