from fastapi import APIRouter

from app.api.v1.product_router import product_router
from app.api.v1.review_router import review_router, product_review_router
from backend.app.api.v1.auth_router import auth_router

router = APIRouter()

router.include_router(auth_router, prefix="/auth")
router.include_router(product_router, prefix="/products")
router.include_router(product_review_router, prefix="/products")
router.include_router(review_router, prefix="/reviews")
