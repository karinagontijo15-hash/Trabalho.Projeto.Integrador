from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.schemas.category import CategoryOut

class TransactionBase(BaseModel):
    type: str = Field(..., pattern="^(income|expense)$", description="'income' para receita, 'expense' para despesa")
    amount: float = Field(..., gt=0, description="O valor deve ser estritamente maior que zero (RN01)")
    transaction_date: date
    description: str = Field(..., min_length=1, max_length=255)
    category_id: Optional[int] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    type: Optional[str] = Field(None, pattern="^(income|expense)$")
    amount: Optional[float] = Field(None, gt=0)
    transaction_date: Optional[date] = None
    description: Optional[str] = Field(None, min_length=1, max_length=255)
    category_id: Optional[int] = None

class TransactionOut(TransactionBase):
    id: int
    user_id: int
    created_at: datetime
    category: Optional[CategoryOut] = None

    class Config:
        from_attributes = True

class FinancialSummary(BaseModel):
    total_income: float
    total_expense: float
    balance: float
    period: str
    total_transactions: int
