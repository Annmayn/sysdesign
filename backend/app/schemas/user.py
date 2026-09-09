from enum import Enum, auto

from pydantic import BaseModel, Field


class UserRole(str, Enum):
    ADMIN = auto()
    EDITOR = auto()


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


class UserOut(BaseModel):
    username: str
    name: str
    email: str

class ReviewUserOut(BaseModel):
    name: str
