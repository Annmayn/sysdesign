from __future__ import annotations

from redis.asyncio import Redis
from sqlmodel import select, text
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions import (
    NotFoundException,
    AlreadyExistsException,
    UnauthorizedException,
)
from app.models.product import Product
from app.models.review import Review
from app.schemas.auth import SessionUser
from app.schemas.filter import ProductFilter
from app.schemas.product import ProductCreate, ProductUpdate
from app.services import BaseDBService
from app.utils.pagination_helper import build_sort_order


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
        self, user: SessionUser, params: ProductFilter
    ) -> list[Product]:
        where_filter = True if not params.name else text(f"name LIKE '%{params.name}%'")
        order_by = build_sort_order(Product, order_by=params.order_by)
        result = await self._db.exec(
            select(Product)
            .where(Product.user_id == user.id, where_filter)
            .order_by(*order_by)
            .limit(params.limit)
            .offset(params.offset)
        )
        product: list[Product] = result.all()
        return product

    async def get_all_products(
        self, user: SessionUser | None, params: ProductFilter
    ) -> list[Product]:
        order_by = build_sort_order(Product, order_by=params.order_by)
        where_filter = True if not params.name else text(f"name LIKE '%{params.name}%'")
        result = await self._db.exec(
            select(Product)
            .where(where_filter)
            .order_by(*order_by)
            .limit(params.limit)
            .offset(params.offset)
        )
        product: list[Product] = result.all()
        return product

    async def get_product_details(self, product_id: int) -> Product:
        result = await self._db.exec(
            select(Product).where(Product.id == product_id)
        )
        product: Product | None = result.first()
        if not product:
            raise NotFoundException(entity_type="Product", entity=str(product_id))
        return product

    async def get_my_product_details(self, user: SessionUser, product_id: int) -> Product:
        result = await self._db.exec(
            select(Product).where(Product.id == product_id, Product.user_id == user.id)
        )
        product: Product | None = result.first()
        if not product:
            raise NotFoundException(entity_type="Product", entity=str(product_id))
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

    async def ensure_product_is_public(self, product_id: int):
        product_res = await self._db.exec(
            select(Product).where(Product.id == product_id)
        )
        product = product_res.first()
        if product is None:
            raise NotFoundException(entity_type="Product", entity=str(product_id))

    async def ensure_user_has_not_reviewed_product(self, user_id: int, product_id: int):
        review_res = await self._db.exec(
            select(Review).where(
                Review.reviewer_id == user_id, Review.product_id == product_id
            )
        )
        review = review_res.first()
        if review is not None:
            raise AlreadyExistsException(
                entity_type="Product review", entity=str(product_id)
            )

    async def ensure_user_does_not_own_product(self, user: SessionUser, product_id: int):
        product = await self.get_product_details(product_id)
        if product.user_id == user.id:
            raise UnauthorizedException()
