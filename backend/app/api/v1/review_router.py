from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.core.dependencies import get_review_service
from app.core.security import get_current_user, get_optional_user
from app.models.product import Product
from app.models.review import Review
from app.schemas.auth import SessionUser
from app.schemas.filter import ReviewFilter
from app.schemas.product import ProductOut
from app.schemas.review import ReviewOut, ReviewCreate, ReviewUpdate
from app.services.review_service import ReviewService

review_router = APIRouter(tags=["Review"])


@review_router.get("/", response_model=list[ReviewOut])
async def get_my_reviews(
    params: Annotated[ReviewFilter, Query()],
    review_service: ReviewService = Depends(get_review_service),
    current_user: SessionUser = Depends(get_current_user),
) -> list[Review]:
    reviews = await review_service.get_my_reviews(current_user, params)
    return reviews


@review_router.get("/{product_id}", response_model=list[ReviewOut])
async def get_all_product_reviews(
    params: Annotated[ReviewFilter, Query()],
    product_id: Annotated[int, Path(title="product id", description="product id")],
    review_service: ReviewService = Depends(get_review_service),
    current_user: SessionUser | None = Depends(get_optional_user),
) -> list[Review]:
    reviews = await review_service.get_all_reviews(current_user, product_id, params)
    return reviews


@review_router.post("/{product_id}", response_model=ReviewOut)
async def add_review(
    review: ReviewCreate,
    product_id: Annotated[int, Path(title="product id", description="product id")],
    review_service: ReviewService = Depends(get_review_service),
    current_user: SessionUser = Depends(get_current_user),
) -> Review:
    review = await review_service.create_review(current_user, product_id, review)
    return review


@review_router.get("/{review_id}", response_model=ReviewOut)
async def get_review(
    review_id: Annotated[int, Path(title="review id", description="review id")],
    review_service: ReviewService = Depends(get_review_service),
    current_user: SessionUser = Depends(get_current_user),
) -> Product:
    review = await review_service.get_review(current_user, review_id)
    return review


@review_router.put("/{product_id}", response_model=ProductOut)
async def update_review(
    review_id: Annotated[int, Path(title="review id", description="review id")],
    review: ReviewUpdate,
    review_service: ReviewService = Depends(get_review_service),
    current_user: SessionUser = Depends(get_current_user),
) -> Review:
    review = await review_service.update_review(current_user, review_id, review)
    return review


@review_router.delete("/{review_id}")
async def delete_review(
    review_id: Annotated[int, Path(title="review id", description="review id")],
    review_service: ReviewService = Depends(get_review_service),
    current_user: SessionUser = Depends(get_current_user),
):
    await review_service.delete_review(current_user, review_id)
    return {"message": "Review deleted"}
