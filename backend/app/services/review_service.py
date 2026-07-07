from __future__ import annotations

from redis.asyncio import Redis
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.exceptions import NotFoundException
from models.product import Product
from models.review import Review
from schemas.auth import SessionUser
from schemas.filter import ReviewFilter
from schemas.review import ReviewCreate, ReviewUpdate
from services import BaseDBService
from services.product_service import ProductService
from utils.pagination_helper import build_sort_order


class ReviewService(BaseDBService):
    def __init__(
        self,
        session: AsyncSession,
        redis_session: Redis,
        product_service: ProductService,
    ):
        super().__init__(session, redis_session)
        self.product_service = product_service

    async def create_review(
        self, user: SessionUser, product_id: int, review: ReviewCreate
    ) -> Review:
        if not await self.product_service.ensure_product_is_public(product_id):
            raise NotFoundException(entity_type="Product", entity=str(product_id))

        review = Review(
            product_id=product_id,
            rating=review.rating,
            review=review.review,
            reviewer_id=user.id,
        )
        return await self.persist(review)

    async def get_my_reviews(
        self, user: SessionUser, params: ReviewFilter
    ) -> list[Review]:
        order_by = build_sort_order(Review, order_by=params.order_by)
        result = await self._db.exec(
            select(Review)
            .where(Review.reviewer_id == user.id)
            .order_by(*order_by)
            .limit(params.limit)
            .offset(params.offset)
        )
        reviews: list[Review] = result.all()
        return reviews

    async def get_all_reviews(
        self, user: SessionUser | None, product_id: int, params: ReviewFilter
    ) -> list[Review]:
        order_by = build_sort_order(Review, order_by=params.order_by)
        result = await self._db.exec(
            select(Review)
            .where(Review.product_id == product_id)
            .order_by(*order_by)
            .limit(params.limit)
            .offset(params.offset)
        )
        reviews: list[Review] = result.all()
        return reviews

    async def get_review(self, user: SessionUser, review_id: int) -> Review:
        result = await self._db.exec(
            select(Review).where(Review.id == review_id, Review.reviewer_id == user.id)
        )
        review: Review | None = result.first()
        return review

    async def update_review(
        self, user: SessionUser, review_id: int, data: ReviewUpdate
    ) -> Product:
        result = await self._db.exec(
            select(Review).where(Review.id == review_id, Review.reviewer_id == user.id)
        )
        review: Review | None = result.first()
        if not review:
            raise NotFoundException(entity_type="Review", entity=str(review_id))
        updated_review_data = data.model_dump(exclude_unset=True)
        review.sqlmodel_update(updated_review_data)
        res = await self.persist(review)
        return res

    async def delete_review(self, user: SessionUser, review_id: int):
        result = await self._db.exec(
            select(Review).where(Review.id == review_id, Product.reviewer_id == user.id)
        )
        review: Review | None = result.first()
        if not review:
            raise NotFoundException(entity_type="Review", entity=str(review_id))
        await self._db.delete(review)
