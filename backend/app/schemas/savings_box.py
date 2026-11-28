from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class SavingsBoxBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    saved_amount: float = Field(0.0, ge=0)

class SavingsBoxCreate(SavingsBoxBase):
    pass

class SavingsBoxUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=255)

class SavingsBoxOperation(BaseModel):
    amount: float = Field(..., gt=0, description="Valor do aporte ou resgate")

class SavingsBoxOut(SavingsBoxBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
