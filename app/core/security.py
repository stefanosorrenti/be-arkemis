from datetime import UTC, datetime
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.core import config


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def create_access_token(
    user_id: int,
    session_id: UUID,
    token_version: int,
    session_expires_at: datetime,
) -> tuple[str, int]:
    now = int(datetime.now(UTC).timestamp())

    expires_in = min(
        config.ACCESS_TOKEN_TTL_MINUTES * 60,
        int(session_expires_at.timestamp()) - now,
    )

    if expires_in <= 0:
        raise ValueError("Authentication session has expired")

    payload = {
        "sub": str(user_id),
        "sid": str(session_id),
        "token_version": token_version,
        "iss": config.JWT_ISSUER,
        "aud": "access",
        "type": "access",
        "iat": now,
        "exp": now + expires_in,
    }

    token = jwt.encode(
        payload,
        config.JWT_ACCESS_SECRET,
        algorithm="HS256",
    )

    return token, expires_in


def decode_access_token(token: str) -> dict:
    payload = jwt.decode(
        token,
        config.JWT_ACCESS_SECRET,
        algorithms=["HS256"],
        issuer=config.JWT_ISSUER,
        audience="access",
        options={
            "require": [
                "sub", "sid", "token_version", "iss",
                "aud", "type", "iat", "exp",
            ],
        },
    )

    if payload["type"] != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    return payload
