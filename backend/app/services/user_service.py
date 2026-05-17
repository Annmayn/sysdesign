from __future__ import annotations

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService
from services import BaseDBService


class UserService(BaseDBService):
    def __init__(self, session: AsyncSession, auth_service: AuthService):
        super().__init__(session)
        self.auth_service = auth_service

    async def create_user(self, user: UserCreate) -> User:
        hashed_pwd = self.auth_service.get_hashed_pwd(user.password)
        user = User(
            name=user.name,
            username=user.username,
            email=user.email,
            pwd_hash=hashed_pwd,
        )
        return await self.persist(user)
