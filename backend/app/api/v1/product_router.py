from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.dependencies import get_product_service
from models.product import Product
from schemas.product import ProductCreate, ProductOut
from services.product_service import ProductService

product_router = APIRouter(tags=["auth"])


@product_router.post("/products", response_model=ProductOut)
async def create_product(
    body: ProductCreate, product_service: ProductService = Depends(get_product_service)
) -> Product:
    user = await product_service.create_product(body)
    return user
