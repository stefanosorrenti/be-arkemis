from datetime import UTC, datetime
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import engine
from app.models import AuthSession, User


bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    unauthorized = HTTPException(
        status_code=401,
        detail="Accesso non valido. Effettua il login.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)

        user_id = int(payload["sub"])

        if not isinstance(payload["sid"], str):
            raise ValueError

        session_id = UUID(payload["sid"])
        token_version = payload["token_version"]
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized from None

    if not 1 <= user_id <= 2**63 - 1:
        raise unauthorized

    if (
        type(token_version) is not int
        or not 0 <= token_version <= 2**31 - 1
    ):
        raise unauthorized

    with Session(engine) as db:
        user = db.get(User, user_id)

        if user is None or not user.is_active:
            raise unauthorized

        if user.token_version != token_version:
            raise unauthorized

        auth_session = db.get(AuthSession, session_id)

        if auth_session is None:
            raise unauthorized

        if auth_session.user_id != user.id:
            raise unauthorized

        if auth_session.revoked_at is not None:
            raise unauthorized

        if auth_session.expires_at <= datetime.now(UTC):
            raise unauthorized

        return {
            "user_id": user.id,
            "role": user.role,
            "session_id": auth_session.id,
            "token_version": user.token_version,
        }


def require_educator(
    user: dict = Depends(get_current_user),
) -> dict:
    if user["role"] != "educator":
        raise HTTPException(
            status_code=403,
            detail="Operazione non consentita.",
        )

    return user


def require_pedagogist(
    user: dict = Depends(get_current_user),
) -> dict:
    if user["role"] != "pedagogist":
        raise HTTPException(
            status_code=403,
            detail="Operazione non consentita.",
        )

    return user
