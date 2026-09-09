from pydantic import BaseModel, Field

from app.schemas.sort_order import ProductSortField, ReviewSortField

class LimitPaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=2, ge=1)

    @property
    def limit(self):
        return self.per_page

    @property
    def offset(self):
        return (self.page - 1) * self.per_page


class ProductFilter(LimitPaginationParams):
    name: str | None = None
    order_by: list[ProductSortField] = Field(default_factory=lambda: [ProductSortField.PRODUCT_UUID])

class ReviewFilter(LimitPaginationParams):
    order_by: list[ReviewSortField] = Field(default_factory=lambda: [ReviewSortField.TIME_DESC])
