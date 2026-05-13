from __future__ import annotations

from app.models.user import UserDB
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService


class UserService:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    def create_user(self, user: UserCreate) -> UserDB:
        hashed_pwd = self.auth_service.get_hashed_pwd(user.password)
        user = UserDB(
            name=user.name,
            username=user.username,
            email=user.email,
            pwd_hash=hashed_pwd,
        )
        return user
