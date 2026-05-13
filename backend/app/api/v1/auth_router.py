from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.dependencies import get_user_service
from app.models.user import UserDB
from app.schemas.user import UserCreate, UserOut
from app.services.user_service import UserService

router = APIRouter(tags=["auth"])


@router.post("/signup", response_model=UserOut)
async def signup(
    body: UserCreate, user_service: UserService = Depends(get_user_service)
) -> UserDB:
    user = user_service.create_user(body)
    return user
