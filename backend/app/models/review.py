from datetime import datetime

from sqlmodel import SQLModel, Field


class Review(SQLModel, table=True):
    __tablename__ = "reviews"

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default=datetime.now(), nullable=False)
    updated_at: datetime = Field(default_factory=datetime.now, nullable=False)
    product_id: int = Field(foreign_key="products.id")
    reviewer_id: int = Field(foreign_key="users.id")
    rating: int = Field(ge=1, le=5)
    review: str | None = Field(default=None)
