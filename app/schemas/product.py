from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(gt=0, description="Цена должна быть больше 0")
    stock: int = Field(ge=0, default=0)
    image_url: Optional[str] = None
    category_id: Optional[int] = None

    @field_validator("price")
    @classmethod
    def price_reasonable(cls, v: Decimal) -> Decimal:
        if v > Decimal("10000000"):
            raise ValueError("Цена не может превышать 10 000 000")
        return v


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, gt=0)
    stock: Optional[int] = Field(default=None, ge=0)
    image_url: Optional[str] = None
    category_id: Optional[int] = None


class ProductRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: Decimal
    stock: int
    image_url: Optional[str]
    category_id: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}