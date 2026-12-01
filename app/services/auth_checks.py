from datetime import UTC, datetime

from app.models import AuthSession, User


def check_actor(
    actor: User | None,
    identity: dict,
) -> None:
    unauthorized = PermissionError(
        "Accesso non valido. Effettua il login."
    )

    if actor is None or not actor.is_active:
        raise unauthorized

    if actor.token_version != identity["token_version"]:
        raise unauthorized


def check_auth_session(
    auth_session: AuthSession | None,
    actor: User,
) -> None:
    unauthorized = PermissionError(
        "Accesso non valido. Effettua il login."
    )

    if auth_session is None:
        raise unauthorized

    if auth_session.user_id != actor.id:
        raise unauthorized

    if auth_session.revoked_at is not None:
        raise unauthorized

    if auth_session.expires_at <= datetime.now(UTC):
        raise unauthorized
