from unittest.mock import AsyncMock

import pytest

from app.models.user import User
from app.schemas.user import UserCreate
from app.services.user_service import UserService
from core.exceptions import EmailExistsException
from tests.services.fakes import FakeAuthService, FakeRedis, FakeResult, FakeSession


@pytest.mark.asyncio
async def test__is_email_exists_returns_true_when_user_found():
    session = FakeSession()
    session.exec = AsyncMock(
        return_value=FakeResult(
            first=User(id=1, name="n", username="u", email="e", pwd_hash="x")
        )
    )
    user_service = UserService(
        session=session, redis_session=FakeRedis(), auth_service=FakeAuthService()
    )

    assert await user_service._is_email_exists("e") is True


@pytest.mark.asyncio
async def test__is_email_exists_returns_false_when_none():
    session = FakeSession()
    session.exec = AsyncMock(return_value=FakeResult(first=None))
    user_service = UserService(
        session=session, redis_session=FakeRedis(), auth_service=FakeAuthService()
    )

    assert await user_service._is_email_exists("e") is False


@pytest.mark.asyncio
async def test_create_user_raises_when_email_exists():
    session = FakeSession()
    user_service = UserService(
        session=session, redis_session=FakeRedis(), auth_service=FakeAuthService()
    )
    user_service._is_email_exists = AsyncMock(return_value=True)

    with pytest.raises(EmailExistsException) as e:
        await user_service.create_user(
            UserCreate(username="u", name="n", email="e@example.com", password="pw")
        )
    assert e.value.email == "e@example.com"


@pytest.mark.asyncio
async def test_create_user_hashes_password_and_persists_user():
    session = FakeSession()
    auth = FakeAuthService()
    user_service = UserService(session=session, redis_session=FakeRedis(), auth_service=auth)
    user_service._is_email_exists = AsyncMock(return_value=False)

    created = User(id=10, name="n", username="u", email="e@example.com", pwd_hash="hashed::pw")
    user_service.persist = AsyncMock(return_value=created)

    res = await user_service.create_user(
        UserCreate(username="u", name="n", email="e@example.com", password="pw")
    )

    assert res is created
    assert auth.hash_calls == ["pw"]
    user_service.persist.assert_awaited_once()
    persisted_user = user_service.persist.await_args.args[0]
    assert isinstance(persisted_user, User)
    assert persisted_user.email == "e@example.com"
    assert persisted_user.pwd_hash == "hashed::pw"
