from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.common import Page
from app.schemas.user import EducatorRead, UserListParams, UserRead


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
