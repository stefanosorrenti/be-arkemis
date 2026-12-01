from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.models import Activity, ActivityType, Document, Subject
from app.schemas.catalog import CatalogListParams, CatalogRead
from app.schemas.common import Page


def list_subjects(
    db: Session,
    params: CatalogListParams,
) -> Page[CatalogRead]:
    filters = []

    if params.state == "active":
        filters.append(Subject.is_active.is_(True))
    elif params.state == "inactive":
        filters.append(Subject.is_active.is_(False))

    has_activities = (
        select(Activity.id)
        .where(Activity.subject_id == Subject.id)
        .exists()
    )

    has_documents = (
        select(Document.id)
        .where(Document.subject_id == Subject.id)
        .exists()
    )

    can_delete = and_(
        Subject.first_used_at.is_(None),
        ~has_activities,
        ~has_documents,
    )

    with db.begin():
        total = db.scalar(
            select(func.count())
            .select_from(Subject)
            .where(*filters)
        )

        rows = db.execute(
            select(Subject, can_delete)
            .where(*filters)
            .order_by(Subject.name, Subject.id)
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        result = Page[CatalogRead](
            items=[
                CatalogRead(
                    id=subject.id,
                    name=subject.name,
                    is_active=subject.is_active,
                    first_used_at=subject.first_used_at,
                    can_delete=deletable,
                    created_at=subject.created_at,
                    updated_at=subject.updated_at,
                    version=subject.version,
                )
                for subject, deletable in rows
            ],
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result


def list_activity_types(
    db: Session,
    params: CatalogListParams,
) -> Page[CatalogRead]:
    filters = []

    if params.state == "active":
        filters.append(ActivityType.is_active.is_(True))
    elif params.state == "inactive":
        filters.append(ActivityType.is_active.is_(False))

    has_activities = (
        select(Activity.id)
        .where(Activity.activity_type_id == ActivityType.id)
        .exists()
    )

    can_delete = and_(
        ActivityType.first_used_at.is_(None),
        ~has_activities,
    )

    with db.begin():
        total = db.scalar(
            select(func.count())
            .select_from(ActivityType)
            .where(*filters)
        )

        rows = db.execute(
            select(ActivityType, can_delete)
            .where(*filters)
            .order_by(ActivityType.name, ActivityType.id)
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        result = Page[CatalogRead](
            items=[
                CatalogRead(
                    id=activity_type.id,
                    name=activity_type.name,
                    is_active=activity_type.is_active,
                    first_used_at=activity_type.first_used_at,
                    can_delete=deletable,
                    created_at=activity_type.created_at,
                    updated_at=activity_type.updated_at,
                    version=activity_type.version,
                )
                for activity_type, deletable in rows
            ],
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result
