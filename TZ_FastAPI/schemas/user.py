from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    balance: float = Field(..., ge=0, description="Balance must be non-negative")


class User(UserBase):
    id: int
    balance: float

    class Config:
        from_attributes = True


class TransferRequest(BaseModel):
    from_user_id: int
    to_user_id: int
    amount: float = Field(..., gt=0, description="Amount must be positive")