from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    price: int = Field(ge=0)
    quantity: int = Field(ge=0)

class ProductUpdate(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=200)
    price: int = Field(ge=0)
    quantity: int = Field(ge=0)

class ProductOut(BaseModel):
    id: int
    name: str
    price: int
    quantity: int
