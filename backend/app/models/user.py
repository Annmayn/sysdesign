from sqlmodel import SQLModel, Field


class UserDB(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    username: str
    email: str
    pwd_hash: str
