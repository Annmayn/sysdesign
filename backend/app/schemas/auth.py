from pydantic import BaseModel


class UserLogin(BaseModel):
    email: str
    password: str

class SessionUser(BaseModel):
    id: int
    email: str