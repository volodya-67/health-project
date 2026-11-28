from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class OrderItemRead(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    price_at_purchase: Decimal

    model_config = {"from_attributes": True}


class OrderRead(BaseModel):
    id: int
    user_id: int
    status: Literal["new", "paid", "shipped", "done"]
    total: Decimal
    created_at: datetime
    items: list[OrderItemRead] = []

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: Literal["new", "paid", "shipped", "done"]