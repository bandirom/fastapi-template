import secrets
from functools import lru_cache
from typing import Literal
from urllib.parse import quote

from pydantic import BaseModel, Field, PostgresDsn, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class JwtTokenSettings(BaseModel):
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15, gt=0)
    REFRESH_TOKEN_EXPIRE_MINUTES: int = Field(default=60 * 24 * 10, gt=0)
    ALGORITHM: Literal["HS256"] = "HS256"
    SECRET_KEY: str = Field(min_length=32)
    REFRESH_SECRET_KEY: str = Field(min_length=32)

    @model_validator(mode="after")
    def secrets_must_differ(self):
        if self.SECRET_KEY == self.REFRESH_SECRET_KEY:
            raise ValueError("Access and refresh JWT secrets must differ")
        return self


class PasswordSettings(BaseModel):
    ARGON2_TIME_COST: int = Field(default=2, gt=0)
    ARGON2_MEMORY_COST_KIB: int = Field(default=19 * 1024, gt=0)
    ARGON2_PARALLELISM: int = Field(default=1, gt=0)


class CorsSettings(BaseModel):
    allow_origins: list[str] = []
    allow_credentials: bool = True
    allow_methods: list[str] = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    allow_headers: list[str] = ["Authorization", "Content-Type"]


class SwaggerSettings(BaseModel):
    enabled: bool = False
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    openapi_url: str = "/api/openapi.json"
    ui_parameters: dict[str, object] = Field(
        default_factory=lambda: {
            "deepLinking": True,
            "displayRequestDuration": True,
            "docExpansion": "list",
            "filter": True,
            "persistAuthorization": False,
        }
    )


class PostgresSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="POSTGRES_", extra="ignore")

    user: str = Field(min_length=1)
    password: SecretStr
    db: str = Field(min_length=1)
    host: str = "localhost"
    port: int = Field(default=5432, ge=1, le=65535)

    @property
    def database_uri(self) -> PostgresDsn:
        return self.build_database_uri(self.db)

    def build_database_uri(self, database_name: str) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=quote(self.user, safe=""),
            password=quote(self.password.get_secret_value(), safe=""),
            host=self.host,
            port=self.port,
            path=quote(database_name, safe=""),
        )


class Settings(BaseSettings):
    postgres: PostgresSettings = Field(default_factory=PostgresSettings)
    redis_url: str = "redis://localhost:6379/0"
    project_name: str = "Template"
    DEBUG: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    jwt: JwtTokenSettings = Field(default_factory=JwtTokenSettings)
    password: PasswordSettings = Field(default_factory=PasswordSettings)
    secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    cors: CorsSettings = Field(default_factory=CorsSettings)
    swagger: SwaggerSettings = Field(default_factory=SwaggerSettings)

    model_config = SettingsConfigDict(env_file=".env", env_prefix="", extra="ignore", env_nested_delimiter="__")

    @property
    def database_uri(self) -> PostgresDsn:
        return self.postgres.database_uri


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
