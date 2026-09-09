from fastapi import Depends
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from redis.asyncio import Redis
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_db
from app.services.auth_service import PasswordHash, AuthService
from app.services.user_service import UserService
from app.core.database import get_redis_db
from app.services.product_service import ProductService
from app.services.review_service import ReviewService


def get_auth_service(
    session: AsyncSession = Depends(get_db),
    redis_session: Redis = Depends(get_redis_db),
) -> AuthService:
    hasher = PasswordHash(
        (
            Argon2Hasher(),
            BcryptHasher(),
        )
    )
    return AuthService(hasher=hasher, session=session, redis_session=redis_session)


def get_user_service(
    session: AsyncSession = Depends(get_db),
    redis_session: Redis = Depends(get_redis_db),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserService:
    return UserService(
        session=session, redis_session=redis_session, auth_service=auth_service
    )


def get_product_service(
    session: AsyncSession = Depends(get_db),
    redis_session: Redis = Depends(get_redis_db),
) -> ProductService:
    return ProductService(session=session, redis_session=redis_session)


def get_review_service(
    session: AsyncSession = Depends(get_db),
    redis_session: Redis = Depends(get_redis_db),
        product_service: ProductService = Depends(get_product_service),
) -> ReviewService:
    return ReviewService(session=session, redis_session=redis_session, product_service=product_service)
