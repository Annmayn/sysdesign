import json
from unittest.mock import AsyncMock

import pytest
from fastapi import Response

from app.models.user import User
from app.schemas.auth import UserLogin
from app.services.auth_service import AuthService
from core.exceptions import EmailPasswordNotMatchException, NotFoundException
from schemas.auth import SessionUser
from tests.services.fakes import FakeHasher, FakeRedis, FakeResult, FakeSession


@pytest.mark.asyncio
async def test__save_session_data_raises_when_user_id_none():
    session = FakeSession()
    redis = FakeRedis()
    hasher = FakeHasher()
    auth_service = AuthService(session=session, redis_session=redis, hasher=hasher)

    user = User(id=None, name="n", username="u", email="e@example.com", pwd_hash="x")
    with pytest.raises(NotFoundException):
        await auth_service._save_session_data(user)


@pytest.mark.asyncio
async def test__save_session_data_sets_redis_and_returns_session_id(monkeypatch):
    session = FakeSession()
    redis = FakeRedis()
    hasher = FakeHasher()
    auth_service = AuthService(session=session, redis_session=redis, hasher=hasher)

    monkeypatch.setattr("uuid.uuid4", lambda: "00000000-0000-0000-0000-000000000000")

    user = User(id=123, name="n", username="u", email="e@example.com", pwd_hash="x")
    session_id = await auth_service._save_session_data(user)

    assert session_id == "00000000-0000-0000-0000-000000000000"
    redis.setex.assert_awaited_once()
    key, ttl, payload = redis.setex.await_args.args
    assert key == "session:00000000-0000-0000-0000-000000000000"
    assert ttl == 86400
    data = json.loads(payload)
    assert data["id"] == 123
    assert data["email"] == "e@example.com"


@pytest.mark.asyncio
async def test_get_user_from_session_id_returns_none_when_missing():
    session = FakeSession()
    redis = FakeRedis()
    redis.get = AsyncMock(return_value=None)
    auth_service = AuthService(session=session, redis_session=redis, hasher=FakeHasher())

    res = await auth_service.get_user_from_session_id("abc")
    assert res is None
    redis.get.assert_awaited_once_with("session:abc")


@pytest.mark.asyncio
async def test_get_user_from_session_id_returns_session_user_when_present():
    session = FakeSession()
    redis = FakeRedis()
    payload = SessionUser(id=1, email="a@b.com").model_dump_json()
    redis.get = AsyncMock(return_value=payload)
    auth_service = AuthService(session=session, redis_session=redis, hasher=FakeHasher())

    res = await auth_service.get_user_from_session_id("sid")
    assert isinstance(res, SessionUser)
    assert res.id == 1
    assert res.email == "a@b.com"


def test_get_hashed_pwd_delegates_to_hasher():
    session = FakeSession()
    redis = FakeRedis()
    hasher = FakeHasher()
    auth_service = AuthService(session=session, redis_session=redis, hasher=hasher)

    res = auth_service.get_hashed_pwd("pw")
    assert res == "hashed::pw"
    assert hasher.hash_calls == ["pw"]


def test_verify_pwd_delegates_to_hasher():
    session = FakeSession()
    redis = FakeRedis()
    hasher = FakeHasher()
    hasher.verify_result = False
    auth_service = AuthService(session=session, redis_session=redis, hasher=hasher)

    res = auth_service.verify_pwd("pw", "hashed")
    assert res is False
    assert hasher.verify_calls == [("pw", "hashed")]


@pytest.mark.asyncio
async def test_login_raises_when_password_mismatch():
    session = FakeSession()
    redis = FakeRedis()
    hasher = FakeHasher()
    hasher.verify_result = False
    auth_service = AuthService(session=session, redis_session=redis, hasher=hasher)

    user = User(id=1, name="n", username="u", email="e@example.com", pwd_hash="hashed::x")
    session.exec = AsyncMock(return_value=FakeResult(one=user))

    with pytest.raises(EmailPasswordNotMatchException):
        await auth_service.login(UserLogin(email="e@example.com", password="wrong"), Response())


@pytest.mark.asyncio
async def test_login_sets_cookie_and_returns_message():
    session = FakeSession()
    redis = FakeRedis()
    hasher = FakeHasher()
    auth_service = AuthService(session=session, redis_session=redis, hasher=hasher)

    user = User(id=1, name="n", username="u", email="e@example.com", pwd_hash="hashed::pw")
    session.exec = AsyncMock(return_value=FakeResult(one=user))

    auth_service._save_session_data = AsyncMock(return_value="sid123")

    response = Response()
    res = await auth_service.login(UserLogin(email="e@example.com", password="pw"), response)

    assert res == {"message": "Login successful"}
    assert response.headers.get("set-cookie") is not None
    assert "session_id=sid123" in response.headers["set-cookie"]


@pytest.mark.asyncio
async def test_logout_deletes_session_key_and_returns_message():
    session = FakeSession()
    redis = FakeRedis()
    auth_service = AuthService(session=session, redis_session=redis, hasher=FakeHasher())

    res = await auth_service.logout("sid")
    redis.delete.assert_awaited_once_with("session:sid")
    assert res == {"message": "Logout successful"}
