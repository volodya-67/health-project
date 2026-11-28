from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    slug: str = Field(min_length=2, max_length=100, pattern=r"^[a-z0-9-]+$")


class CategoryRead(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}