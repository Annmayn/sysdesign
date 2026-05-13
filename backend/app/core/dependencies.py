from fastapi import Depends
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

from app.services.auth_service import PasswordHash, AuthService
from app.services.user_service import UserService


def get_auth_service() -> AuthService:
    hasher = PasswordHash(
        (
            Argon2Hasher(),
            BcryptHasher(),
        )
    )
    return AuthService(hasher=hasher)


def get_user_service(
    auth_service: AuthService = Depends(get_auth_service),
) -> UserService:
    return UserService(auth_service=auth_service)
