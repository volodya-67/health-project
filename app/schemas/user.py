from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=100, description="Пароль минимум 6 символов")
    full_name: str = Field(min_length=2, max_length=255)

    @field_validator("password")
    @classmethod
    def password_not_whitespace(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Пароль не может состоять только из пробелов")
        return v


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: Literal["buyer", "admin"]
    created_at: datetime

    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"