from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

password_hash = PasswordHash((BcryptHasher(),))


class AuthService:
    def __init__(self, hasher: PasswordHash):
        self.hasher = hasher

    def get_hashed_pwd(self, password: str) -> str:
        return self.hasher.hash(password)

    def verify_pwd(self, password: str, hashed_pwd: str) -> bool:
        return self.hasher.verify(password, hashed_pwd)
