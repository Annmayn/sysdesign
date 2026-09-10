from typing import Literal

from pydantic import PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Postgres
    ENV: Literal["development", "testing", "production"]
    PSQL_USER: str
    PSQL_PASSWORD: str
    PSQL_DB: str
    PSQL_HOST: str
    PSQL_PORT: int

    # Redis
    REDIS_HOST: str
    REDIS_PORT: int

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.PSQL_USER,
            password=self.PSQL_PASSWORD,
            host=self.PSQL_HOST,
            port=self.PSQL_PORT,
            path=self.PSQL_DB,
        )


settings = Settings()
