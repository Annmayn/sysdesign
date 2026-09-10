from __future__ import annotations

from redis.asyncio import Redis
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions import NotFoundException, AlreadyExistsException
from app.models.product import Product
from app.models.review import Review
from app.models.user import User
from app.schemas.auth import SessionUser
from app.schemas.filter import ReviewFilter
from app.schemas.review import ReviewCreate, ReviewUpdate, ReviewOut
from app.schemas.user import ReviewUserOut
from app.services import BaseDBService
from app.services.product_service import ProductService
from app.utils.pagination_helper import build_sort_order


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
        await self.product_service.ensure_product_is_public(product_id)
        await self.product_service.ensure_user_has_not_reviewed_product(
            user.id, product_id
        )
        await self.product_service.ensure_user_does_not_own_product(user, product_id)

        review = Review(
            product_id=product_id,
            rating=review.rating,
            review=review.review,
            reviewer_id=user.id,
        )
        return await self.persist(review)

    async def get_my_reviews(
        self, user: SessionUser, params: ReviewFilter
    ) -> list[ReviewOut]:
        order_by = build_sort_order(Review, order_by=params.order_by)
        result = await self._db.exec(
            select(Review)
            .where(Review.reviewer_id == user.id)
            .order_by(*order_by)
            .limit(params.limit)
            .offset(params.offset)
        )
        reviews: list[ReviewOut] = []
        for review in result.all():
            reviews.append(
                ReviewOut(id=review.id, rating=review.rating, review=review.review)
            )

        return reviews

    async def get_all_reviews(
        self, user: SessionUser | None, product_id: int, params: ReviewFilter
    ) -> list[ReviewOut]:
        order_by = build_sort_order(Review, order_by=params.order_by)
        result = await self._db.exec(
            select(Review, User)
            .join(User)
            .where(Review.product_id == product_id)
            .order_by(*order_by)
            .limit(params.limit)
            .offset(params.offset)
        )
        reviews: list[ReviewOut] = []
        for review, reviewing_user in result.all():
            reviews.append(
                ReviewOut(
                    id=review.id,
                    rating=review.rating,
                    review=review.review,
                    reviewer=ReviewUserOut(name=reviewing_user.name),
                )
            )
        return reviews

    async def update_review(
        self, user: SessionUser, product_id: int, data: ReviewUpdate
    ) -> ReviewOut:
        result = await self._db.exec(
            select(Review).where(
                Review.product_id == product_id, Review.reviewer_id == user.id
            )
        )
        review: Review | None = result.first()
        if not review:
            raise NotFoundException(entity_type="Review", entity=str(product_id))
        updated_review_data = data.model_dump(exclude_unset=True)
        review.sqlmodel_update(updated_review_data)
        res = await self.persist(review)
        return ReviewOut(id=res.id, rating=res.rating, review=res.review)

    async def delete_review(self, user: SessionUser, review_id: int):
        result = await self._db.exec(
            select(Review).where(Review.id == review_id, Product.user_id == user.id)
        )
        review: Review | None = result.first()
        if not review:
            raise NotFoundException(entity_type="Review", entity=str(review_id))
        await self._db.delete(review)
