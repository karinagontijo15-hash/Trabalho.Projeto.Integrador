from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field

class GoalBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    target_amount: float = Field(..., gt=0)
    current_amount: float = Field(0.0, ge=0)
    deadline: Optional[date] = None

class GoalCreate(GoalBase):
    pass

class GoalUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    target_amount: Optional[float] = Field(None, gt=0)
    current_amount: Optional[float] = Field(None, ge=0)
    deadline: Optional[date] = None

class GoalOut(GoalBase):
    id: int
    user_id: int
    progress_percentage: float
    created_at: datetime

    class Config:
        from_attributes = True
