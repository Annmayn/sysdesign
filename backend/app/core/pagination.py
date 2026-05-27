from pydantic import BaseModel, Field


class LimitPaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=2, ge=1)

    @property
    def limit(self):
        return self.per_page

    @property
    def offset(self):
        return (self.page-1) * self.per_page
