import json
import uuid

from fastapi import Response
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher
from redis.asyncio import Redis
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.schemas.auth import UserLogin
from app.services import BaseDBService
from core.exceptions import EmailPasswordNotMatchException

password_hash = PasswordHash((BcryptHasher(),))


class AuthService(BaseDBService):
    def __init__(
        self, session: AsyncSession, redis_session: Redis, hasher: PasswordHash
    ):
        super().__init__(session, redis_session)
        self.hasher = hasher

    def get_hashed_pwd(self, password: str) -> str:
        return self.hasher.hash(password)

    def verify_pwd(self, password: str, hashed_pwd: str) -> bool:
        return self.hasher.verify(password, hashed_pwd)

    async def login(self, body: UserLogin, response: Response):
        result = await self._db.exec(select(User).where(User.email == body.email))
        user = result.one()
        if user is None or not self.verify_pwd(body.password, user.pwd_hash):
            raise EmailPasswordNotMatchException()
        session_id = await self._save_session_data(user=user)
        response.set_cookie("session_id", session_id, httponly=True)
        return {"message": "Login successful"}

    async def _save_session_data(self, user: User) -> str:
        session_id = str(uuid.uuid4())
        session_data = dict(
            id=user.id,
            email=user.email,
        )
        await self._redis.setex(
            f"session:{session_id}", 86400, json.dumps(session_data)
        )
        return session_id
