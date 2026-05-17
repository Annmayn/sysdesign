from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.dependencies import get_product_service
from models.product import Product
from schemas.product import ProductCreate, ProductOut, ProductUpdate
from services.product_service import ProductService

product_router = APIRouter(tags=["auth"])


@product_router.post("/", response_model=ProductOut)
async def create_product(
    product: ProductCreate, product_service: ProductService = Depends(get_product_service)
) -> Product:
    product = await product_service.create_product(product)
    return product

@product_router.put("/", response_model=ProductOut)
async def update_product(product: ProductUpdate, product_service: ProductService = Depends(get_product_service)) -> Product:
    product = await product_service.update_product(product)
    return product