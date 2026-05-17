from fastapi import Depends
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.auth_service import PasswordHash, AuthService
from app.services.user_service import UserService
from services.product_service import ProductService


def get_auth_service() -> AuthService:
    hasher = PasswordHash(
        (
            Argon2Hasher(),
            BcryptHasher(),
        )
    )
    return AuthService(hasher=hasher)


def get_user_service(
    session: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserService:
    return UserService(session=session, auth_service=auth_service)


def get_product_service(
    session: AsyncSession = Depends(get_db),
) -> ProductService:
    return ProductService(session=session)
