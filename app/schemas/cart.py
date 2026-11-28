from decimal import Decimal

from pydantic import BaseModel, Field


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, default=1, description="Количество не меньше 1")


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, description="Количество не меньше 1")


class CartItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int
    product_name: str
    price: Decimal
    total: Decimal

    model_config = {"from_attributes": True}