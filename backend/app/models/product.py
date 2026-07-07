import uuid
from datetime import datetime

import uuid6
from sqlmodel import SQLModel, Field


class Product(SQLModel, table=True):
    __tablename__ = "products"

    id: int | None = Field(default=None, primary_key=True)
    product_uuid: uuid.UUID = Field(default_factory=uuid6.uuid7)
    created_at: datetime = Field(default=datetime.now(), nullable=True)
    updated_at: datetime = Field(default_factory=datetime.now, nullable=True)
    name: str = Field(min_length=1, max_length=200)
    price: int = Field(ge=0)
    quantity: int = Field(ge=0)
    user_id: int = Field(default=None, foreign_key="users.id")
