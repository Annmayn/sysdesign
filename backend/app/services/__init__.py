from typing import TypeVar

T = TypeVar("T")


class BaseDBService:
    def __init__(self, session):
        self._db = session

    async def persist(self, instance: T) -> T:
        self._db.add(instance)
        await self._db.flush()
        return instance
