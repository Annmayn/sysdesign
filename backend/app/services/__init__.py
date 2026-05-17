from typing import TypeVar

from redis.asyncio import Redis
from sqlmodel.ext.asyncio.session import AsyncSession

T = TypeVar("T")


class BaseDBService:
    def __init__(self, session: AsyncSession, redis_session: Redis):
        self._db = session
        self._redis = redis_session

    async def persist(self, instance: T) -> T:
        self._db.add(instance)
        await self._db.flush()
        return instance
