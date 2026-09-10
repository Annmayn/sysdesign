from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from core.exceptions import NotFoundException
from schemas.auth import SessionUser
from schemas.filter import ProductFilter
from schemas.product import ProductCreate, ProductUpdate
from services.product_service import ProductService
from tests.services.fakes import FakeProduct, FakeRedis, FakeResult, FakeSession


@pytest.mark.asyncio
async def test_create_product_persists_product():
    session = FakeSession()
    product_service = ProductService(session=session, redis_session=FakeRedis())
    product_service.persist = AsyncMock(side_effect=lambda p: p)

    user = SessionUser(id=7, email="e@example.com")
    res = await product_service.create_product(user, ProductCreate(name="p", price=10, quantity=3))

    assert res.name == "p"
    assert res.price == 10
    assert res.quantity == 3
    assert res.user_id == 7
    product_service.persist.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_my_products_returns_list_from_db():
    session = FakeSession()
    expected = [FakeProduct(id=1, user_id=7), FakeProduct(id=2, user_id=7)]
    session.exec = AsyncMock(return_value=FakeResult(all_=expected))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    user = SessionUser(id=7, email="e@example.com")
    params = ProductFilter()
    res = await product_service.get_my_products(user, params)

    assert res == expected
    session.exec.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_all_products_returns_list_from_db():
    session = FakeSession()
    expected = [FakeProduct(id=1, user_id=7)]
    session.exec = AsyncMock(return_value=FakeResult(all_=expected))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    params = ProductFilter()
    res = await product_service.get_all_products(None, params)

    assert res == expected
    session.exec.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_product_details_raises_when_missing():
    session = FakeSession()
    session.exec = AsyncMock(return_value=FakeResult(first=None))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    user = SessionUser(id=7, email="e@example.com")
    with pytest.raises(NotFoundException):
        await product_service.get_my_product_details(user, 123)


@pytest.mark.asyncio
async def test_get_product_details_returns_product_when_found():
    session = FakeSession()
    prod = FakeProduct(id=1, user_id=7)
    session.exec = AsyncMock(return_value=FakeResult(first=prod))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    user = SessionUser(id=7, email="e@example.com")
    res = await product_service.get_my_product_details(user, 1)
    assert res is prod


@pytest.mark.asyncio
async def test_update_product_raises_when_missing():
    session = FakeSession()
    session.exec = AsyncMock(return_value=FakeResult(first=None))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    user = SessionUser(id=7, email="e@example.com")
    with pytest.raises(NotFoundException):
        await product_service.update_product(user, 1, ProductUpdate(name="x"))


@pytest.mark.asyncio
async def test_update_product_applies_patch_and_persists():
    session = FakeSession()
    prod = FakeProduct(id=1, user_id=7, name="old", price=1, quantity=1)
    session.exec = AsyncMock(return_value=FakeResult(first=prod))
    product_service = ProductService(session=session, redis_session=FakeRedis())
    product_service.persist = AsyncMock(return_value=prod)

    user = SessionUser(id=7, email="e@example.com")
    res = await product_service.update_product(user, 1, ProductUpdate(name="new", price=5))

    assert res is prod
    assert prod.name == "new"
    assert prod.price == 5
    assert prod.updated_with == {"name": "new", "price": 5}
    product_service.persist.assert_awaited_once_with(prod)


@pytest.mark.asyncio
async def test_delete_product_raises_when_missing():
    session = FakeSession()
    session.exec = AsyncMock(return_value=FakeResult(first=None))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    user = SessionUser(id=7, email="e@example.com")
    with pytest.raises(NotFoundException):
        await product_service.delete_product(user, 1)


@pytest.mark.asyncio
async def test_delete_product_deletes_when_found():
    session = FakeSession()
    prod = FakeProduct(id=1, user_id=7)
    session.exec = AsyncMock(return_value=FakeResult(first=prod))
    product_service = ProductService(session=session, redis_session=FakeRedis())

    user = SessionUser(id=7, email="e@example.com")
    await product_service.delete_product(user, 1)
    session.delete.assert_awaited_once_with(prod)
