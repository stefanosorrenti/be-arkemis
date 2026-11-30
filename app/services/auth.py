from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import config
from app.core.security import create_access_token, verify_password
from app.models import AuthSession, User
from app.schemas.auth import TokenRead
from app.schemas.user import UserRead


def login(db: Session, email: str, password: str) -> TokenRead:
    invalid_credentials = PermissionError(
        "Email o password non valide."
    )

    with db.begin():
        user = db.scalar(
            select(User)
            .where(User.email == email.strip().lower())
            .with_for_update()
        )

        if user is None or not user.is_active:
            raise invalid_credentials

        if not verify_password(password, user.password_hash):
            raise invalid_credentials

        now = datetime.now(UTC)

        auth_session = AuthSession(
            id=uuid4(),
            user_id=user.id,
            created_at=now,
            updated_at=now,
            expires_at=now + timedelta(
                minutes=config.ACCESS_TOKEN_TTL_MINUTES
            ),
        )

        db.add(auth_session)
        db.flush()

        token, expires_in = create_access_token(
            user_id=user.id,
            session_id=auth_session.id,
            token_version=user.token_version,
            session_expires_at=auth_session.expires_at,
        )

        result = TokenRead(
            access_token=token,
            expires_in=expires_in,
        )

    return result


def get_profile(db: Session, identity: dict) -> UserRead:
    with db.begin():
        user = db.get(User, identity["user_id"])

        if user is None:
            raise PermissionError(
                "Accesso non valido. Effettua il login."
            )

        result = UserRead.model_validate(user)

    return result


def logout(db: Session, identity: dict) -> None:
    unauthorized = PermissionError(
        "Accesso non valido. Effettua il login."
    )

    with db.begin():
        user = db.get(
            User,
            identity["user_id"],
            with_for_update=True,
        )

        if user is None or not user.is_active:
            raise unauthorized

        if user.token_version != identity["token_version"]:
            raise unauthorized

        auth_session = db.get(
            AuthSession,
            identity["session_id"],
            with_for_update=True,
        )

        if auth_session is None:
            raise unauthorized

        if auth_session.user_id != user.id:
            raise unauthorized

        if auth_session.revoked_at is not None:
            raise unauthorized

        if auth_session.expires_at <= datetime.now(UTC):
            raise unauthorized

        auth_session.revoked_at = datetime.now(UTC)
        auth_session.updated_at = auth_session.revoked_at
