import os
from pathlib import Path
from dotenv import load_dotenv

# Load env file
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

def required(name):
    value = os.environ.get(name, "")

    if not value.strip():
        raise ValueError(f"Missing environment variable: {name}")

    return value


# Database
DATABASE_URL = required("DATABASE_URL")

if not DATABASE_URL.startswith("postgresql+psycopg://"):
    raise ValueError("DATABASE_URL must use postgresql+psycopg")


# Authentication
JWT_ACCESS_SECRET = required("JWT_ACCESS_SECRET")
JWT_REFRESH_SECRET = required("JWT_REFRESH_SECRET")

if len(JWT_ACCESS_SECRET.encode("utf-8")) < 32:
    raise ValueError("JWT_ACCESS_SECRET must contain at least 32 bytes")

if len(JWT_REFRESH_SECRET.encode("utf-8")) < 32:
    raise ValueError("JWT_REFRESH_SECRET must contain at least 32 bytes")

if JWT_ACCESS_SECRET == JWT_REFRESH_SECRET:
    raise ValueError("JWT secrets must be different")

JWT_ISSUER = "be-arkemis"
ACCESS_TOKEN_TTL_MINUTES = 60
REFRESH_TOKEN_TTL_DAYS = 7


# Browser access
ALLOWED_ORIGINS = required("ALLOWED_ORIGINS").split(",")
ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS]


# Refresh cookie
cookie_secure = os.environ.get("COOKIE_SECURE", "true").lower()

if cookie_secure not in ("true", "false"):
    raise ValueError("COOKIE_SECURE must be true or false")

COOKIE_SECURE = cookie_secure == "true"


# PDF storage
STORAGE_ROOT = Path(required("STORAGE_ROOT"))

if not STORAGE_ROOT.is_absolute():
    raise ValueError("STORAGE_ROOT must be an absolute path")

MAX_PDF_BYTES = 10_000_000


# Logs
LOG_LEVEL = "INFO"
