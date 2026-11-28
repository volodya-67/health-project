from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class HealthRecordCreate(BaseModel):
    date: date
    weight: Decimal = Field(gt=10, lt=500, description="Вес в кг, от 10 до 500")
    height: Decimal = Field(gt=50, lt=300, description="Рост в см, от 50 до 300")
    blood_pressure: Optional[str] = Field(default=None, max_length=10)
    steps: int = Field(ge=0, le=200000, default=0)
    notes: Optional[str] = None

    @field_validator("blood_pressure")
    @classmethod
    def validate_pressure(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        parts = v.split("/")
        if len(parts) != 2 or not all(p.strip().isdigit() for p in parts):
            raise ValueError("Давление должно быть в формате '120/80'")
        return v


class HealthRecordUpdate(BaseModel):
    date: Optional[date] = None
    weight: Optional[Decimal] = Field(default=None, gt=10, lt=500)
    height: Optional[Decimal] = Field(default=None, gt=50, lt=300)
    blood_pressure: Optional[str] = Field(default=None, max_length=10)
    steps: Optional[int] = Field(default=None, ge=0, le=200000)
    notes: Optional[str] = None


class HealthRecordRead(BaseModel):
    id: int
    user_id: int
    date: date
    weight: Decimal
    height: Decimal
    bmi: Optional[Decimal]
    blood_pressure: Optional[str]
    steps: int
    notes: Optional[str]

    model_config = {"from_attributes": True}