from __future__ import annotations

from redis.asyncio import Redis
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService
from app.core.exceptions import EmailExistsException
from app.services import BaseDBService


class UserService(BaseDBService):
    def __init__(
        self, session: AsyncSession, redis_session: Redis, auth_service: AuthService
    ):
        super().__init__(session=session, redis_session=redis_session)
        self.auth_service = auth_service

    async def _is_email_exists(self, email: str) -> bool:
        res = await self._db.exec(select(User).where(User.email == email))
        user = res.first()
        return user is not None

    async def create_user(self, user: UserCreate) -> User:
        if await self._is_email_exists(user.email):
            raise EmailExistsException(email=user.email)
        hashed_pwd = self.auth_service.get_hashed_pwd(user.password)
        user = User(
            name=user.name,
            username=user.username,
            email=user.email,
            pwd_hash=hashed_pwd,
        )
        return await self.persist(user)
