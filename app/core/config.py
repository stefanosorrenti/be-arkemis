"""Read and validate environment variables without loading a .env file."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


class ConfigurationError(ValueError):
    """Invalid startup configuration, without exposing secret values."""


def required(name: str) -> str:
    value = os.environ.get(name, "")
    if not value.strip():
        raise ConfigurationError(f"{name} must be set and must not be empty.")
    return value


def positive_integer(name: str, default: int) -> int:
    raw = os.environ.get(name, str(default))
    if not raw.isascii() or not raw.isdecimal() or int(raw) < 1:
        raise ConfigurationError(f"{name} must be a positive integer.")
    return int(raw)


def boolean(name: str, default: bool) -> bool:
    raw = os.environ.get(name, str(default)).lower()
    if raw not in {"true", "false"}:
        raise ConfigurationError(f"{name} must be true or false.")
    return raw == "true"


@dataclass(frozen=True)
class Settings:
    app_env: str
    database_url: str = field(repr=False)
    jwt_access_secret: str = field(repr=False)
    jwt_refresh_secret: str = field(repr=False)
    jwt_issuer: str
    access_token_ttl_minutes: int
    refresh_token_ttl_days: int
    allowed_origins: tuple[str, ...]
    cookie_secure: bool
    storage_root: Path
    max_pdf_bytes: int
    log_level: str


def load_settings() -> Settings:
    """Validate configuration only; do not connect to DB or create storage."""
    app_env = os.environ.get("APP_ENV", "development")
    if app_env not in {"development", "production"}:
        raise ConfigurationError("APP_ENV must be development or production.")

    database_url = required("DATABASE_URL")
    try:
        database = urlsplit(database_url)
        valid_database = (
            database.scheme == "postgresql+psycopg"
            and bool(database.hostname)
            and bool(database.path.strip("/"))
            and not database.fragment
            and (database.port is None or 1 <= database.port <= 65535)
        )
    except ValueError:
        valid_database = False
    if not valid_database:
        raise ConfigurationError(
            "DATABASE_URL must be a postgresql+psycopg URL with host and database."
        ) from None

    access_secret = required("JWT_ACCESS_SECRET")
    refresh_secret = required("JWT_REFRESH_SECRET")
    if any(len(secret.encode("utf-8")) < 32 for secret in (access_secret, refresh_secret)):
        raise ConfigurationError("JWT secrets must each contain at least 32 bytes.")
    if access_secret == refresh_secret:
        raise ConfigurationError("JWT_ACCESS_SECRET and JWT_REFRESH_SECRET must differ.")

    origins = tuple(origin.strip() for origin in required("ALLOWED_ORIGINS").split(","))
    for origin in origins:
        try:
            parsed = urlsplit(origin)
            valid_origin = (
                parsed.scheme in {"http", "https"}
                and bool(parsed.hostname)
                and not any((
                    parsed.path, parsed.query, parsed.fragment,
                    parsed.username, parsed.password,
                ))
                and not any(char.isspace() for char in origin)
                and "*" not in origin
                and (parsed.port is None or 1 <= parsed.port <= 65535)
            )
        except ValueError:
            valid_origin = False
        if not valid_origin:
            raise ConfigurationError(
                "ALLOWED_ORIGINS must contain exact HTTP(S) origins, separated by commas, "
                "without paths, credentials or wildcards."
            ) from None
        if app_env == "production" and parsed.scheme != "https":
            raise ConfigurationError("Production ALLOWED_ORIGINS must use HTTPS.")

    cookie_secure = boolean("COOKIE_SECURE", True)
    if not cookie_secure and (
        app_env != "development"
        or any(
            urlsplit(origin).hostname not in {"localhost", "127.0.0.1", "::1"}
            for origin in origins
        )
    ):
        raise ConfigurationError("COOKIE_SECURE=false is allowed only for local development.")

    storage_root = Path(required("STORAGE_ROOT"))
    if not storage_root.is_absolute():
        raise ConfigurationError("STORAGE_ROOT must be an absolute Linux path.")

    max_pdf_bytes = positive_integer("MAX_PDF_BYTES", 10_000_000)
    if max_pdf_bytes != 10_000_000:
        raise ConfigurationError(
            "MAX_PDF_BYTES must be 10000000, as specified by the API contract."
        )

    log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
    if log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ConfigurationError(
            "LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR or CRITICAL."
        )

    return Settings(
        app_env=app_env,
        database_url=database_url,
        jwt_access_secret=access_secret,
        jwt_refresh_secret=refresh_secret,
        jwt_issuer=required("JWT_ISSUER").strip(),
        access_token_ttl_minutes=positive_integer("ACCESS_TOKEN_TTL_MINUTES", 60),
        refresh_token_ttl_days=positive_integer("REFRESH_TOKEN_TTL_DAYS", 7),
        allowed_origins=origins,
        cookie_secure=cookie_secure,
        storage_root=storage_root,
        max_pdf_bytes=max_pdf_bytes,
        log_level=log_level,
    )
