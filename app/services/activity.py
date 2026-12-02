from datetime import UTC, datetime
from operator import attrgetter

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.errors import AppError
from app.models import (
    Activity,
    ActivityStudent,
    ActivityType,
    Appointment,
    AppointmentStudent,
    AuthSession,
    Student,
    StudySession,
    Subject,
    User,
)
from app.schemas.activity import (
    ActivityCatalogRead,
    ActivityCreate,
    ActivityListParams,
    ActivityRead,
    ActivityStudentRead,
)
from app.schemas.common import Page
from app.schemas.user import ActorRead, EducatorRead
from app.services.auth_checks import check_actor, check_auth_session


def create_activity(
    db: Session,
    session_id: int,
    data: ActivityCreate,
    expected_appointment_version: int,
    identity: dict,
) -> ActivityRead:
    with db.begin():
        # 1. Lock the appointment.
        appointment = db.get(
            Appointment,
            session_id,
            with_for_update=True,
        )

        if appointment is None:
            raise AppError(
                "not_found",
                "Sessione non trovata.",
            )

        # 2. Lock the users and check authentication.
        users = db.scalars(
            select(User)
            .where(
                User.id.in_([
                    identity["user_id"],
                    appointment.educator_id,
                ])
            )
            .order_by(User.id)
            .with_for_update()
        ).all()

        users_by_id = {user.id: user for user in users}
        actor = users_by_id.get(identity["user_id"])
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

        # 3. Check the session, parent version and status.
        study_session = db.get(StudySession, session_id)

        if study_session is None:
            raise AppError(
                "not_found",
                "Sessione non trovata.",
            )

        if appointment.version != expected_appointment_version:
            raise AppError(
                "stale_version",
                "L'appuntamento è stato modificato. Ricarica i dati.",
            )

        if appointment.status != "completed":
            raise AppError(
                "invalid_appointment_state",
                "Le attività richiedono un appuntamento completato.",
            )

        # 4. Check that every selected student was present.
        participants = db.scalars(
            select(AppointmentStudent)
            .where(
                AppointmentStudent.appointment_id == appointment.id,
                AppointmentStudent.student_id.in_(data.student_ids),
            )
            .order_by(AppointmentStudent.student_id)
        ).all()

        if len(participants) != len(data.student_ids):
            raise AppError(
                "invalid_activity_participant",
                "I ragazzi devono appartenere alla sessione.",
            )

        for participant in participants:
            if participant.attendance != "present":
                raise AppError(
                    "invalid_activity_participant",
                    "Le attività possono essere attribuite solo ai presenti.",
                )

        students = db.scalars(
            select(Student)
            .where(Student.id.in_(data.student_ids))
            .order_by(Student.id)
            .with_for_update()
        ).all()

        # 5. Lock and check the selected catalogs.
        subject = db.get(
            Subject,
            data.subject_id,
            with_for_update=True,
        )

        if subject is None:
            raise AppError(
                "not_found",
                "Materia non trovata.",
            )

        activity_type = db.get(
            ActivityType,
            data.activity_type_id,
            with_for_update=True,
        )

        if activity_type is None:
            raise AppError(
                "not_found",
                "Tipologia di attività non trovata.",
            )

        if not subject.is_active or not activity_type.is_active:
            raise AppError(
                "inactive_resource",
                "Materia e tipologia devono essere attive.",
            )

        # 6. Record the first use of each catalog.
        now = datetime.now(UTC)

        if subject.first_used_at is None:
            subject.first_used_at = now
            subject.updated_at = now
            subject.version += 1

        if activity_type.first_used_at is None:
            activity_type.first_used_at = now
            activity_type.updated_at = now
            activity_type.version += 1

        # 7. Save the activity and update its parent.
        activity = Activity(
            session_id=study_session.appointment_id,
            subject_id=subject.id,
            activity_type_id=activity_type.id,
            description=data.description,
            updated_by=actor.id,
            created_at=now,
            updated_at=now,
            student_links=[
                ActivityStudent(student_id=student.id)
                for student in students
            ],
        )

        db.add(activity)

        appointment.version += 1
        appointment.updated_by = actor.id
        appointment.updated_at = now
        study_session.updated_at = now

        db.flush()

        # 8. Prepare the response before closing the transaction.
        educator = users_by_id[appointment.educator_id]

        result = ActivityRead(
            id=activity.id,
            session_id=activity.session_id,
            appointment_starts_at=appointment.starts_at,
            educator=EducatorRead.model_validate(educator),
            subject=ActivityCatalogRead.model_validate(subject),
            activity_type=ActivityCatalogRead.model_validate(activity_type),
            description=activity.description,
            students=[
                ActivityStudentRead.model_validate(student)
                for student in students
            ],
            created_at=activity.created_at,
            updated_at=activity.updated_at,
            updated_by=ActorRead.model_validate(actor),
            version=activity.version,
            appointment_version=appointment.version,
        )

    return result


def list_activities(
    db: Session,
    params: ActivityListParams,
) -> Page[ActivityRead]:
    with db.begin():
        total = db.scalar(
            select(func.count()).select_from(Activity)
        )

        rows = db.execute(
            select(Activity, Appointment)
            .join(
                Appointment,
                Activity.session_id == Appointment.id,
            )
            .options(
                joinedload(Appointment.educator),
                joinedload(Activity.subject),
                joinedload(Activity.activity_type),
                joinedload(Activity.updated_by_user),
                selectinload(Activity.student_links)
                .joinedload(ActivityStudent.participation)
                .joinedload(AppointmentStudent.student),
            )
            .order_by(
                Appointment.starts_at.desc(),
                Activity.id.desc(),
            )
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        items = []

        for activity, appointment in rows:
            links = sorted(
                activity.student_links,
                key=attrgetter("student_id"),
            )

            items.append(
                ActivityRead(
                    id=activity.id,
                    session_id=activity.session_id,
                    appointment_starts_at=appointment.starts_at,
                    educator=appointment.educator,
                    subject=activity.subject,
                    activity_type=activity.activity_type,
                    description=activity.description,
                    students=[
                        link.participation.student
                        for link in links
                    ],
                    created_at=activity.created_at,
                    updated_at=activity.updated_at,
                    updated_by=activity.updated_by_user,
                    version=activity.version,
                    appointment_version=appointment.version,
                )
            )

        result = Page[ActivityRead](
            items=items,
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result


def delete_activity(
    db: Session,
    activity_id: int,
    expected_version: int,
    expected_appointment_version: int,
    identity: dict,
) -> int:
    with db.begin():
        # Individua il padre senza caricare l'attività.
        session_id = db.scalar(
            select(Activity.session_id)
            .where(Activity.id == activity_id)
        )

        if session_id is None:
            raise AppError(
                "not_found",
                "Attività non trovata.",
            )

        appointment = db.get(
            Appointment,
            session_id,
            with_for_update=True,
        )

        if appointment is None:
            raise AppError(
                "not_found",
                "Appuntamento non trovato.",
            )

        # Ricontrolla autenticazione e ruolo nella transazione.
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

        # Rilegge l'attività dopo aver bloccato il padre.
        activity = db.scalar(
            select(Activity)
            .where(
                Activity.id == activity_id,
                Activity.session_id == session_id,
            )
            .with_for_update()
        )
        study_session = db.get(StudySession, session_id)

        if activity is None:
            raise AppError(
                "not_found",
                "Attività non trovata.",
            )

        if (
            appointment.version != expected_appointment_version
            or activity.version != expected_version
        ):
            raise AppError(
                "stale_version",
                "I dati sono stati modificati. Ricarica i dati.",
            )

        db.delete(activity)

        now = datetime.now(UTC)
        appointment.version += 1
        appointment.updated_by = actor.id
        appointment.updated_at = now
        study_session.updated_at = now

        appointment_version = appointment.version

    return appointment_version
