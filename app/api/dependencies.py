from uuid import UUID

import jwt
from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import engine
from app.models import AuthSession, User
from app.services.auth_checks import check_actor, check_auth_session


bearer = HTTPBearer(auto_error=False)


def get_expected_version(
    values: list[str] = Header(alias="X-Expected-Version"),
) -> int:
    invalid = HTTPException(
        status_code=422,
        detail="I dati inviati non sono validi.",
    )

    if len(values) != 1:
        raise invalid

    value = values[0]

    if not value.isascii() or not value.isdecimal():
        raise invalid

    try:
        version = int(value)
    except ValueError:
        raise invalid

    if version < 1:
        raise invalid

    return version


def get_expected_appointment_version(
    values: list[str] = Header(alias="X-Expected-Appointment-Version"),
) -> int:
    return get_expected_version(values)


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

        try:
            check_actor(user, {"token_version": token_version})

            auth_session = db.get(AuthSession, session_id)
            check_auth_session(auth_session, user)
        except PermissionError:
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
