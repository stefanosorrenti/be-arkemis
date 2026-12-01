from datetime import UTC, datetime

from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import (
    Activity,
    ActivityType,
    AuthSession,
    Document,
    Subject,
    User,
)
from app.schemas.catalog import (
    CatalogCreate,
    CatalogListParams,
    CatalogRead,
    CatalogUpdate,
)
from app.schemas.common import Page
from app.services.auth_checks import check_actor, check_auth_session


def create_subject(
    db: Session,
    data: CatalogCreate,
    identity: dict,
) -> CatalogRead:
    try:
        with db.begin():
            actor = db.get(
                User,
                identity["user_id"],
                with_for_update=True,
            )

            check_actor(actor, identity)

            auth_session = db.get(
                AuthSession,
                identity["session_id"],
                with_for_update=True,
            )

            check_auth_session(auth_session, actor)

            if actor.role != "educator":
                raise AppError(
                    "forbidden",
                    "Operazione non consentita.",
                )

            subject = Subject(
                name=data.name,
                is_active=True,
            )

            db.add(subject)
            db.flush()

            result = CatalogRead(
                id=subject.id,
                name=subject.name,
                is_active=subject.is_active,
                first_used_at=subject.first_used_at,
                can_delete=True,
                created_at=subject.created_at,
                updated_at=subject.updated_at,
                version=subject.version,
            )

    except IntegrityError as exc:
        if exc.orig.diag.constraint_name == "uq_subjects_name_lower":
            raise AppError(
                "duplicate_catalog_name",
                "Esiste già una materia con questo nome.",
            )

        raise

    return result


def create_activity_type(
    db: Session,
    data: CatalogCreate,
    identity: dict,
) -> CatalogRead:
    try:
        with db.begin():
            actor = db.get(
                User,
                identity["user_id"],
                with_for_update=True,
            )

            check_actor(actor, identity)

            auth_session = db.get(
                AuthSession,
                identity["session_id"],
                with_for_update=True,
            )

            check_auth_session(auth_session, actor)

            if actor.role != "educator":
                raise AppError(
                    "forbidden",
                    "Operazione non consentita.",
                )

            activity_type = ActivityType(
                name=data.name,
                is_active=True,
            )

            db.add(activity_type)
            db.flush()

            result = CatalogRead(
                id=activity_type.id,
                name=activity_type.name,
                is_active=activity_type.is_active,
                first_used_at=activity_type.first_used_at,
                can_delete=True,
                created_at=activity_type.created_at,
                updated_at=activity_type.updated_at,
                version=activity_type.version,
            )

    except IntegrityError as exc:
        if exc.orig.diag.constraint_name == "uq_activity_types_name_lower":
            raise AppError(
                "duplicate_catalog_name",
                "Esiste già una tipologia di attività con questo nome.",
            )

        raise

    return result


def update_subject(
    db: Session,
    subject_id: int,
    data: CatalogUpdate,
    expected_version: int,
    identity: dict,
) -> CatalogRead:
    changes = data.model_dump(exclude_unset=True)

    try:
        with db.begin():
            # 1. Check the user and authentication session.
            actor = db.get(
                User,
                identity["user_id"],
                with_for_update=True,
            )

            check_actor(actor, identity)

            auth_session = db.get(
                AuthSession,
                identity["session_id"],
                with_for_update=True,
            )

            check_auth_session(auth_session, actor)

            if actor.role != "educator":
                raise AppError(
                    "forbidden",
                    "Operazione non consentita.",
                )

            # 2. Lock the subject and check its version.
            subject = db.get(
                Subject,
                subject_id,
                with_for_update=True,
            )

            if subject is None:
                raise AppError(
                    "not_found",
                    "Materia non trovata.",
                )

            if subject.version != expected_version:
                raise AppError(
                    "stale_version",
                    "La materia è stata modificata. Ricarica i dati.",
                )

            # 3. Apply only actual changes.
            changed = False

            for field, value in changes.items():
                if getattr(subject, field) != value:
                    setattr(subject, field, value)
                    changed = True

            if changed:
                subject.version += 1
                subject.updated_at = datetime.now(UTC)
                db.flush()

            # 4. Check whether the subject can be deleted.
            can_delete = False

            if subject.first_used_at is None:
                has_activities = (
                    select(Activity.id)
                    .where(Activity.subject_id == subject.id)
                    .exists()
                )

                has_documents = (
                    select(Document.id)
                    .where(Document.subject_id == subject.id)
                    .exists()
                )

                can_delete = db.scalar(
                    select(and_(~has_activities, ~has_documents))
                )

            result = CatalogRead(
                id=subject.id,
                name=subject.name,
                is_active=subject.is_active,
                first_used_at=subject.first_used_at,
                can_delete=can_delete,
                created_at=subject.created_at,
                updated_at=subject.updated_at,
                version=subject.version,
            )

    except IntegrityError as exc:
        if exc.orig.diag.constraint_name == "uq_subjects_name_lower":
            raise AppError(
                "duplicate_catalog_name",
                "Esiste già una materia con questo nome.",
            )

        raise

    return result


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
