from __future__ import annotations

from pygments.lexers import data
from redis.asyncio import Redis
from sqlmodel import select, delete
from sqlmodel.ext.asyncio.session import AsyncSession

from core.exceptions import NotFoundException
from core.pagination import LimitPaginationParams
from models.product import Product
from schemas.auth import SessionUser
from schemas.product import ProductCreate, ProductUpdate, ProductPagination
from services import BaseDBService


class ProductService(BaseDBService):
    def __init__(self, session: AsyncSession, redis_session: Redis):
        super().__init__(session, redis_session)

    async def create_product(
        self, user: SessionUser, product: ProductCreate
    ) -> Product:
        product = Product(
            name=product.name,
            quantity=product.quantity,
            price=product.price,
            user_id=user.id,
        )
        return await self.persist(product)

    async def get_my_products(
        self, user: SessionUser, params: ProductPagination
    ) -> list[Product]:
        result = await self._db.exec(
            select(Product)
            .where(Product.user_id == user.id)
            .order_by(params.order)
            .limit(params.limit)
            .offset(params.offset)
        )
        product: list[Product] = result.all()
        return product

    async def get_all_products(
        self, user: SessionUser | None, params: ProductPagination
    ) -> list[Product]:
        result = await self._db.exec(
            select(Product)
            .order_by(params.order)
            .limit(params.limit)
            .offset(params.offset)
        )
        product: list[Product] = result.all()
        return product

    async def get_product_details(self, user: SessionUser, product_id: int) -> Product:
        result = await self._db.exec(
            select(Product).where(Product.id == product_id, Product.user_id == user.id)
        )
        product: Product | None = result.first()
        if not product:
            raise NotFoundException(entity_type="Product", entity=str(data.id))
        return product

    async def update_product(
        self, user: SessionUser, product_id: int, data: ProductUpdate
    ) -> Product:
        result = await self._db.exec(
            select(Product).where(Product.id == product_id, Product.user_id == user.id)
        )
        product: Product | None = result.first()
        if not product:
            raise NotFoundException(entity_type="Product", entity=str(product_id))
        updated_product_data = data.model_dump(exclude_unset=True)
        product.sqlmodel_update(updated_product_data)
        res = await self.persist(product)
        return res

    async def delete_product(self, user: SessionUser, product_id: int):
        result = await self._db.exec(
            select(Product).where(Product.id == product_id, Product.user_id == user.id)
        )
        product: Product | None = result.first()
        if not product:
            raise NotFoundException(entity_type="Product", entity=str(product_id))
        await self._db.delete(product)
        await self._db.commit()
