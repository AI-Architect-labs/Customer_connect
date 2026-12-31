import re
from functools import lru_cache
from secrets import token_urlsafe
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Customer Connect API"
    environment: Literal["development", "test", "production"] = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./customer_connect.db"
    jwt_secret: str = Field(default_factory=lambda: token_urlsafe(48), repr=False)
    access_token_expire_minutes: int = Field(default=1440, ge=1, le=10080)
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    default_phone_region: str = "IN"
    public_api_origin: str = "http://localhost:8000"
    media_root: str = "data/uploads"
    # "database" suits hosts whose disk is erased on restart.
    media_storage: Literal["disk", "database"] = "disk"
    # Each shop also opens at {slug}.{shop_domain} when this is set. Needs wildcard DNS and TLS.
    shop_domain: str = ""
    # Header holding the visitor address, set only behind an edge that overwrites it.
    client_ip_header: str = ""

    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            value.strip().rstrip("/")
            for value in self.cors_origins.split(",")
            if value.strip()
        ]

    @field_validator("shop_domain")
    @classmethod
    def plain_domain(cls, value: str) -> str:
        value = value.strip().lower()
        if value and not re.fullmatch(
            r"([a-z0-9-]+\.)*localhost(:[0-9]+)?|([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9]", value
        ):
            raise ValueError("SHOP_DOMAIN is a bare domain such as example.com")
        return value

    @model_validator(mode="after")
    def validate_runtime(self):
        production = self.environment == "production"
        origins = [*self.cors_origin_list, self.public_api_origin]
        for origin in origins:
            parsed = urlsplit(origin)
            if (
                parsed.scheme not in ({"https"} if production else {"http", "https"})
                or not parsed.hostname
                or parsed.username
                or parsed.password
                or parsed.path not in {"", "/"}
                or parsed.query
                or parsed.fragment
                or "*" in origin
            ):
                raise ValueError(
                    "Expected a concrete HTTP(S) origin, with HTTPS in production"
                )
        if production:
            if (
                "jwt_secret" not in self.model_fields_set
                or len(self.jwt_secret) < 32
                or any(
                    word in self.jwt_secret.lower()
                    for word in ("change-this", "replace-me", "changeme", "development-only")
                )
            ):
                raise ValueError("Set a strong random JWT_SECRET for production")
            if not self.database_url.startswith("postgresql+psycopg://"):
                raise ValueError(
                    "Production requires a PostgreSQL psycopg database URL"
                )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
