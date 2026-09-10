from __future__ import annotations

from fastapi import APIRouter, Depends, Path, Query
from typing import Annotated

from app.core.dependencies import get_product_service
from app.core.security import get_current_user, get_optional_user
from app.models.product import Product
from app.schemas.auth import SessionUser
from app.schemas.filter import ProductFilter
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate
from app.services.product_service import ProductService

product_router = APIRouter(tags=["Product"])


@product_router.get("/", response_model=list[ProductOut])
async def get_my_products(
    params: Annotated[ProductFilter, Query()],
    product_service: ProductService = Depends(get_product_service),
    current_user: SessionUser = Depends(get_current_user),
) -> list[Product]:
    product = await product_service.get_my_products(current_user, params)
    return product


@product_router.get("/all", response_model=list[ProductOut])
async def get_all_products(
    params: Annotated[ProductFilter, Query()],
    product_service: ProductService = Depends(get_product_service),
    current_user: SessionUser | None = Depends(get_optional_user),
) -> list[Product]:
    product = await product_service.get_all_products(current_user, params)
    return product


@product_router.post("/", response_model=ProductOut)
async def create_product(
    product: ProductCreate,
    product_service: ProductService = Depends(get_product_service),
    current_user: SessionUser = Depends(get_current_user),
) -> Product:
    product = await product_service.create_product(current_user, product)
    return product


@product_router.get("/{product_id}", response_model=ProductOut)
async def get_product(
    product_id: Annotated[int, Path(title="product id", description="product id")],
    product_service: ProductService = Depends(get_product_service),
    current_user: SessionUser = Depends(get_current_user),
) -> Product:
    product = await product_service.get_my_product_details(current_user, product_id)
    return product


@product_router.put("/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: Annotated[int, Path(title="product id", description="product id")],
    product: ProductUpdate,
    product_service: ProductService = Depends(get_product_service),
    current_user: SessionUser = Depends(get_current_user),
) -> Product:
    product = await product_service.update_product(current_user, product_id, product)
    return product


@product_router.delete("/{product_id}")
async def delete_product(
    product_id: Annotated[int, Path(title="product id", description="product id")],
    product_service: ProductService = Depends(get_product_service),
    current_user: SessionUser = Depends(get_current_user),
):
    await product_service.delete_product(current_user, product_id)
    return {"message": "Product deleted"}
