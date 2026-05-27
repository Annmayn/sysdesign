from typing import Literal

from pydantic import BaseModel, Field

from core.pagination import LimitPaginationParams
from models.product import Product


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    price: int = Field(ge=0)
    quantity: int = Field(ge=0)

class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    price: int | None = Field(default=None, ge=0)
    quantity: int | None = Field(default=None, ge=0)

class ProductOut(BaseModel):
    id: int
    name: str
    price: int
    quantity: int

class ProductPagination(LimitPaginationParams):
    order_by: Literal["product_uuid", "name", "price", "quantity"] = "id"
    order_direction: Literal["asc", "desc"] = "asc"

    _sort_map = {
        "product_uuid": Product.product_uuid,
        "name": Product.name,
        "price": Product.price,
        "quantity": Product.quantity,
    }

    @property
    def order(self):
        column = self._sort_map[self.order_by]
        if self.order_direction == "asc":
            return column.asc()
        return column.desc()