from datetime import date as date_type, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class TransactionCreate(BaseModel):
    date: date_type
    description: str
    amount: float
    category: Optional[str] = None  # if omitted, auto-categorized


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: date_type
    description: str
    amount: float
    category: str
    auto_categorized: int
    created_at: Optional[datetime] = None


class TransactionUpdateCategory(BaseModel):
    category: str


class BudgetCreate(BaseModel):
    category: str
    monthly_limit: float


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category: str
    monthly_limit: float
