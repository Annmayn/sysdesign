from __future__ import annotations

from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import persist
from app.models.user import User
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService


class UserService:
    def __init__(self, session: AsyncSession, auth_service: AuthService):
        self.auth_service = auth_service
        self._db = session

    async def create_user(self, user: UserCreate) -> User:
        hashed_pwd = self.auth_service.get_hashed_pwd(user.password)
        user = User(
            name=user.name,
            username=user.username,
            email=user.email,
            pwd_hash=hashed_pwd,
        )
        return await persist(self._db, user)
