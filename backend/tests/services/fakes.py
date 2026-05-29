from __future__ import annotations

from unittest.mock import AsyncMock


class FakeHasher:
    def __init__(self):
        self.hash_calls: list[str] = []
        self.verify_calls: list[tuple[str, str]] = []
        self.verify_result = True

    def hash(self, password: str) -> str:
        self.hash_calls.append(password)
        return f"hashed::{password}"

    def verify(self, password: str, hashed_pwd: str) -> bool:
        self.verify_calls.append((password, hashed_pwd))
        return self.verify_result


class FakeRedis:
    def __init__(self):
        self.store: dict = {}
        self.setex = AsyncMock()
        self.get = AsyncMock()
        self.delete = AsyncMock()


class FakeResult:
    def __init__(self, *, one=None, first=None, all_=None):
        self._one = one
        self._first = first
        self._all = all_ if all_ is not None else []

    def one(self):
        return self._one

    def first(self):
        return self._first

    def all(self):
        return self._all


class FakeSession:
    def __init__(self):
        self.added: list = []
        self.flushed = 0
        self.exec = AsyncMock()
        self.delete = AsyncMock()

    def add(self, instance):
        self.added.append(instance)

    async def flush(self):
        self.flushed += 1


class FakeAuthService:
    def __init__(self):
        self.hash_calls: list[str] = []

    def get_hashed_pwd(self, password: str) -> str:
        self.hash_calls.append(password)
        return f"hashed::{password}"


class FakeProduct:
    def __init__(
        self,
        *,
        id: int,
        user_id: int,
        name: str = "n",
        price: int = 1,
        quantity: int = 1,
    ):
        self.id = id
        self.user_id = user_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.updated_with = None

    def sqlmodel_update(self, data):
        self.updated_with = dict(data)
        for key, value in data.items():
            setattr(self, key, value)
