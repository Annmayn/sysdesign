from __future__ import annotations

from fastapi import APIRouter, Depends, Response

from app.core.dependencies import get_user_service
from app.models.user import User
from app.schemas.user import UserCreate, UserOut
from app.services.user_service import UserService
from app.core.dependencies import get_auth_service
from app.core.security import get_current_user, cookie_scheme
from app.schemas.auth import UserLogin
from app.services.auth_service import AuthService

auth_router = APIRouter(tags=["Auth"])


@auth_router.post("/signup", response_model=UserOut)
async def signup(
    body: UserCreate, user_service: UserService = Depends(get_user_service)
) -> User:
    user = await user_service.create_user(body)
    return user


@auth_router.post("/login", response_model=dict[str, str])
async def login(
    body: UserLogin,
    response: Response,
    auth_service: AuthService = Depends(get_auth_service),
) -> dict[str, str]:
    res = await auth_service.login(body, response)
    return res


@auth_router.post("/logout")
async def logout(
    auth_service: AuthService = Depends(get_auth_service),
    session_id: str = Depends(cookie_scheme),
) -> dict[str, str]:
    res = await auth_service.logout(session_id)
    return res
