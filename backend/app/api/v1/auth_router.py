from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.dependencies import get_user_service
from app.models.user import User
from app.schemas.user import UserCreate, UserOut
from app.services.user_service import UserService

auth_router = APIRouter(tags=["auth"])


@auth_router.post("/signup", response_model=UserOut)
async def signup(
    body: UserCreate, user_service: UserService = Depends(get_user_service)
) -> User:
    user = await user_service.create_user(body)
    return user
