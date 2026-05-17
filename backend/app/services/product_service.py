from __future__ import annotations

from redis.asyncio import Redis
from sqlmodel.ext.asyncio.session import AsyncSession

from core.exceptions import NotFoundException
from models.product import Product
from schemas.product import ProductCreate, ProductUpdate
from services import BaseDBService


class ProductService(BaseDBService):
    def __init__(self, session: AsyncSession, redis_session: Redis):
        super().__init__(session, redis_session)

    async def create_product(self, product: ProductCreate) -> Product:
        product = Product(
            name=product.name,
            quantity=product.quantity,
            price=product.price,
        )
        return await self.persist(product)

    async def update_product(self, data: ProductUpdate) -> Product:
        product = await self._db.get(Product, data.id)
        if not product:
            raise NotFoundException(entity_type="Product", entity=str(data.id))
        product.name = data.name
        product.quantity = data.quantity
        product.price = data.price
        res = await self.persist(product)
        return res
