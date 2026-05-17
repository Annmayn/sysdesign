from typing import Literal

from pydantic import PostgresDsn, computed_field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Postgres
    ENV: Literal["development", "testing", "production"] = "development"
    PSQL_USER: str = "sysd"
    PSQL_PASSWORD: str = "sysd"
    PSQL_DB: str = "sysdesign"
    PSQL_HOST: str = "127.0.0.1"
    PSQL_PORT: int = 5432

    # Redis
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.PSQL_USER,
            password=self.PSQL_PASSWORD,
            host=self.PSQL_HOST,
            port=self.PSQL_PORT,
            path=self.PSQL_DB
        )


settings = Settings()
