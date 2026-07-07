from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    review: str

class ReviewUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    eview: str | None = Field(default=None)

class ReviewOut(BaseModel):
    id: int
    rating: int
    review: str

