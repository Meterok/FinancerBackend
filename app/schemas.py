from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GoalCreate(BaseModel):
    name: str = Field(min_length=1)
    target_amount: float = Field(gt=0)
    current_amount: float = Field(default=0.0, ge=0)
    deadline: Optional[str] = None


class GoalUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    target_amount: Optional[float] = Field(None, gt=0)
    current_amount: Optional[float] = Field(None, ge=0)
    deadline: Optional[str] = None


class GoalOut(BaseModel):
    id: int
    user_id: int
    name: str
    target_amount: float
    current_amount: float
    deadline: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OperationCreate(BaseModel):
    type: Literal["income", "expense", "deposit", "withdrawal", "transfer"]
    category: str = Field(min_length=1)
    amount: float = Field(gt=0)
    comment: Optional[str] = None
    date: datetime


class OperationUpdate(BaseModel):
    type: Optional[Literal["income", "expense", "deposit", "withdrawal", "transfer"]] = None
    category: Optional[str] = Field(None, min_length=1)
    amount: Optional[float] = Field(None, gt=0)
    comment: Optional[str] = None
    date: Optional[datetime] = None


class OperationOut(BaseModel):
    id: int
    user_id: int
    type: str
    category: str
    amount: float
    comment: Optional[str]
    date: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
