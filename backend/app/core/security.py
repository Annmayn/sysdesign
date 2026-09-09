from fastapi import Request, Depends, Header
from fastapi.security import APIKeyCookie

from app.core.dependencies import get_auth_service
from app.core.exceptions import NotFoundException, UnauthorizedException
from app.schemas.auth import SessionUser
from app.services.auth_service import AuthService

# shows lock icon in swagger
cookie_scheme = APIKeyCookie(name="session_id", auto_error=False)


async def get_current_user(
    session_id: str = Depends(cookie_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> SessionUser:
    if not session_id:
        raise UnauthorizedException()
    user =  await auth_service.get_user_from_session_id(session_id=session_id)
    if not user:
        raise UnauthorizedException()
    return user


async def get_optional_user(
    session_id=Header(None, alias="session_id", include_in_schema=False),
    auth_service: AuthService = Depends(get_auth_service),
):
    if not session_id:
        return None
    return await auth_service.get_user_from_session_id(session_id=session_id)
