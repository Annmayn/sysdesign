from __future__ import annotations

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from models.product import Product
from schemas.product import ProductCreate, ProductUpdate
from services import BaseDBService


class ProductService(BaseDBService):
    def __init__(self, session: AsyncSession):
        super().__init__(session)

    async def create_product(self, product: ProductCreate) -> Product:
        product = Product(
            name=product.name,
            quantity=product.quantity,
            price=product.price,
        )
        return await self.persist(product)

    async def update_product(self, data: ProductUpdate) -> Product:
        product = await self._db.get(Product, data.id)
        product.name = data.name
        product.quantity = data.quantity
        product.price = data.price
        return await self.persist(product)
