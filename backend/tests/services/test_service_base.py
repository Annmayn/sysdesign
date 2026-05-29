import pytest

from app.services import BaseDBService
from tests.services.fakes import FakeRedis, FakeSession


@pytest.mark.asyncio
async def test_persist_adds_and_flushes_and_returns_instance():
    session = FakeSession()
    redis = FakeRedis()
    base_db_service = BaseDBService(session=session, redis_session=redis)

    obj = object()
    res = await base_db_service.persist(obj)

    assert res is obj
    assert session.added == [obj]
    assert session.flushed == 1
