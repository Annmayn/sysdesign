from __future__ import annotations

from sqlmodel.ext.asyncio.session import AsyncSession

from core.database import persist
from models.product import Product
from schemas.product import ProductCreate


class ProductService:
    def __init__(self, session: AsyncSession):
        self._db = session

    async def create_product(self, product: ProductCreate) -> Product:
        product = Product(
            name=product.name,
            quantity=product.quantity,
            price=product.price,
        )
        return await persist(self._db, product)
