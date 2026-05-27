from pydantic import BaseModel


class LimitPaginationParams(BaseModel):
    page: int = 1
    per_page: int = 2

    @property
    def limit(self):
        return self.page * self.per_page

    @property
    def offset(self):
        return self.per_page
