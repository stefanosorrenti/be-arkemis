from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.core.security import hash_password
from app.models import AuthSession, User
from app.schemas.common import Page
from app.schemas.user import EducatorCreate, EducatorRead, UserListParams, UserRead


def create_educator(
    db: Session,
    data: EducatorCreate,
    identity: dict,
) -> UserRead:
    unauthorized = PermissionError(
        "Accesso non valido. Effettua il login."
    )

    try:
        with db.begin():
            actor = db.get(
                User,
                identity["user_id"],
                with_for_update=True,
            )

            if actor is None or not actor.is_active:
                raise unauthorized

            if actor.token_version != identity["token_version"]:
                raise unauthorized

            auth_session = db.get(
                AuthSession,
                identity["session_id"],
                with_for_update=True,
            )

            if auth_session is None:
                raise unauthorized

            if auth_session.user_id != actor.id:
                raise unauthorized

            if auth_session.revoked_at is not None:
                raise unauthorized

            if auth_session.expires_at <= datetime.now(UTC):
                raise unauthorized

            if actor.role != "pedagogist":
                raise AppError(
                    "forbidden",
                    "Operazione non consentita.",
                )

            educator = User(
                first_name=data.first_name,
                last_name=data.last_name,
                email=data.email.lower(),
                password_hash=hash_password(data.password),
                role="educator",
                is_active=True,
            )

            db.add(educator)
            db.flush()

            result = UserRead.model_validate(educator)

    except IntegrityError as exc:
        if exc.orig.diag.constraint_name == "uq_users_email":
            raise AppError(
                "email_already_exists",
                "Email già utilizzata.",
            ) from None

        raise

    return result


def list_users(
    db: Session,
    params: UserListParams,
) -> Page[UserRead]:
    filters = []

    if params.is_active is not None:
        filters.append(User.is_active == params.is_active)

    with db.begin():
        total = db.scalar(
            select(func.count()).select_from(User).where(*filters)
        )

        users = db.scalars(
            select(User)
            .where(*filters)
            .order_by(User.last_name, User.first_name, User.id)
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        result = Page[UserRead](
            items=[UserRead.model_validate(user) for user in users],
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result


def list_educators(
    db: Session,
    params: UserListParams,
) -> Page[EducatorRead]:
    filters = [User.role == "educator"]

    if params.is_active is not None:
        filters.append(User.is_active == params.is_active)

    with db.begin():
        total = db.scalar(
            select(func.count()).select_from(User).where(*filters)
        )

        educators = db.scalars(
            select(User)
            .where(*filters)
            .order_by(User.last_name, User.first_name, User.id)
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        result = Page[EducatorRead](
            items=[
                EducatorRead.model_validate(educator)
                for educator in educators
            ],
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result
