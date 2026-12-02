from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.errors import AppError
from app.models import (
    Appointment,
    AppointmentStudent,
    AuthSession,
    Student,
    StudySession,
    User,
)
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentListParams,
    AppointmentRead,
    AttendanceWrite,
    OutcomeRead,
    OutcomeWrite,
    ParticipantRead,
)
from app.schemas.common import Page
from app.schemas.user import ActorRead, EducatorRead
from app.services.auth_checks import check_actor, check_auth_session
from app.services.student import check_assigned_educator


def create_appointment(
    db: Session,
    data: AppointmentCreate,
    identity: dict,
) -> AppointmentRead:
    ends_at = data.starts_at + timedelta(minutes=data.duration_minutes)

    try:
        with db.begin():
            # 1. Lock the resources in a consistent order.
            users = db.scalars(
                select(User)
                .where(User.id.in_([identity["user_id"], data.educator_id]))
                .order_by(User.id)
                .with_for_update()
            ).all()

            users_by_id = {user.id: user for user in users}

            auth_session = db.get(
                AuthSession,
                identity["session_id"],
                with_for_update=True,
            )

            students = db.scalars(
                select(Student)
                .where(Student.id.in_(data.student_ids))
                .order_by(Student.id)
                .with_for_update()
            ).all()

            # 2. Check access and selected resources.
            actor = users_by_id.get(identity["user_id"])
            check_actor(actor, identity)
            check_auth_session(auth_session, actor)

            if actor.role != "educator":
                raise AppError(
                    "forbidden",
                    "Operazione non consentita.",
                )

            educator = users_by_id.get(data.educator_id)
            check_assigned_educator(educator)

            if len(students) != len(data.student_ids):
                raise AppError(
                    "not_found",
                    "Uno o più ragazzi non sono stati trovati.",
                )

            for student in students:
                if student.archived_at is not None:
                    raise AppError(
                        "inactive_resource",
                        "Un ragazzo selezionato è archiviato.",
                    )

            # 3. Check students' overlapping appointments.
            conflict = db.scalar(
                select(Appointment.id)
                .join(
                    AppointmentStudent,
                    AppointmentStudent.appointment_id == Appointment.id,
                )
                .where(
                    AppointmentStudent.student_id.in_(data.student_ids),
                    Appointment.status != "cancelled",
                    Appointment.starts_at < ends_at,
                    Appointment.ends_at > data.starts_at,
                )
                .limit(1)
            )

            if conflict is not None:
                raise AppError(
                    "appointment_overlap",
                    "Un ragazzo ha già un appuntamento in questo intervallo.",
                )

            # 4. Save the appointment together with its participants.
            appointment = Appointment(
                educator_id=educator.id,
                starts_at=data.starts_at,
                ends_at=ends_at,
                updated_by=actor.id,
                participants=[
                    AppointmentStudent(student_id=student.id)
                    for student in students
                ],
            )

            db.add(appointment)
            db.flush()

            result = AppointmentRead(
                id=appointment.id,
                educator=EducatorRead.model_validate(educator),
                starts_at=appointment.starts_at,
                ends_at=appointment.ends_at,
                duration_minutes=data.duration_minutes,
                status=appointment.status,
                cancelled_at=appointment.cancelled_at,
                session_id=None,
                participants=[
                    ParticipantRead(
                        student_id=student.id,
                        first_name=student.first_name,
                        last_name=student.last_name,
                        attendance=None,
                    )
                    for student in students
                ],
                created_at=appointment.created_at,
                updated_at=appointment.updated_at,
                updated_by=ActorRead.model_validate(actor),
                outcome_updated_by=None,
                outcome_updated_at=None,
                version=appointment.version,
            )

    except IntegrityError as exc:
        if exc.orig.diag.constraint_name == "ex_appointments_educator_time":
            raise AppError(
                "appointment_overlap",
                "L'educatore ha già un appuntamento in questo intervallo.",
            )

        raise

    return result


def list_appointments(
    db: Session,
    params: AppointmentListParams,
) -> Page[AppointmentRead]:
    with db.begin():
        total = db.scalar(
            select(func.count()).select_from(Appointment)
        )

        appointments = db.scalars(
            select(Appointment)
            .options(
                joinedload(Appointment.educator),
                joinedload(Appointment.updated_by_user),
                joinedload(Appointment.outcome_updated_by_user),
                joinedload(Appointment.study_session),
                selectinload(Appointment.participants)
                .joinedload(AppointmentStudent.student),
            )
            .order_by(Appointment.starts_at, Appointment.id)
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        result = Page[AppointmentRead](
            items=[
                AppointmentRead.model_validate(a)
                for a in appointments
            ],
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result


def get_appointment(
    db: Session,
    appointment_id: int,
) -> AppointmentRead:
    with db.begin():
        appointment = db.scalar(
            select(Appointment)
            .where(Appointment.id == appointment_id)
            .options(
                joinedload(Appointment.educator),
                joinedload(Appointment.updated_by_user),
                joinedload(Appointment.outcome_updated_by_user),
                joinedload(Appointment.study_session),
                selectinload(Appointment.participants)
                .joinedload(AppointmentStudent.student),
            )
        )

        if appointment is None:
            raise AppError(
                "not_found",
                "Appuntamento non trovato.",
            )

        result = AppointmentRead.model_validate(appointment)

    return result


def cancel_appointment(
    db: Session,
    appointment_id: int,
    expected_version: int,
    identity: dict,
) -> tuple[AppointmentRead, bool]:
    with db.begin():
        # 1. Lock the appointment.
        appointment = db.get(
            Appointment,
            appointment_id,
            with_for_update=True,
        )

        if appointment is None:
            raise AppError(
                "not_found",
                "Appuntamento non trovato.",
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

        # 3. Check the version and appointment status.
        if appointment.version != expected_version:
            raise AppError(
                "stale_version",
                "L'appuntamento è stato modificato. Ricarica i dati.",
            )

        if appointment.status not in ("scheduled", "cancelled"):
            raise AppError(
                "invalid_appointment_state",
                "Non è possibile annullare un appuntamento concluso.",
            )

        changed = appointment.status == "scheduled"

        if changed:
            # 4. Lock the participants' student records.
            student_ids = select(AppointmentStudent.student_id).where(
                AppointmentStudent.appointment_id == appointment.id
            )

            db.scalars(
                select(Student)
                .where(Student.id.in_(student_ids))
                .order_by(Student.id)
                .with_for_update()
            ).all()

            # 5. Record the cancellation.
            now = datetime.now(UTC)

            appointment.status = "cancelled"
            appointment.cancelled_at = now
            appointment.updated_at = now
            appointment.updated_by = actor.id
            appointment.version += 1

            db.flush()

        # 6. Load the related data and prepare the response.
        appointment = db.scalar(
            select(Appointment)
            .where(Appointment.id == appointment_id)
            .options(
                joinedload(Appointment.educator),
                joinedload(Appointment.updated_by_user),
                joinedload(Appointment.outcome_updated_by_user),
                joinedload(Appointment.study_session),
                selectinload(Appointment.participants)
                .joinedload(AppointmentStudent.student),
            )
        )

        result = AppointmentRead.model_validate(appointment)

    return result, changed


def record_outcome(
    db: Session,
    appointment_id: int,
    data: OutcomeWrite,
    expected_version: int,
    identity: dict,
) -> OutcomeRead:
    with db.begin():
        # 1. Lock the appointment.
        appointment = db.get(
            Appointment,
            appointment_id,
            with_for_update=True,
        )

        if appointment is None:
            raise AppError(
                "not_found",
                "Appuntamento non trovato.",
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

        # 3. Check the version and appointment status.
        if appointment.version != expected_version:
            raise AppError(
                "stale_version",
                "L'appuntamento è stato modificato. Ricarica i dati.",
            )

        if appointment.status != "scheduled":
            raise AppError(
                "invalid_appointment_state",
                "Le presenze possono essere registrate solo per un appuntamento programmato.",
            )

        # 4. Check that the request includes every participant.
        participants = db.scalars(
            select(AppointmentStudent)
            .where(AppointmentStudent.appointment_id == appointment.id)
            .order_by(AppointmentStudent.student_id)
        ).all()

        attendances_by_id = {
            attendance.student_id: attendance.status
            for attendance in data.attendances
        }

        participant_ids = [
            participant.student_id
            for participant in participants
        ]

        if set(attendances_by_id) != set(participant_ids):
            raise AppError(
                "validation_error",
                "Indica la presenza di tutti e soli i partecipanti.",
            )

        # 5. Lock the students and check the appointment end time.
        db.scalars(
            select(Student)
            .where(Student.id.in_(participant_ids))
            .order_by(Student.id)
            .with_for_update()
        ).all()

        now = datetime.now(UTC)

        if appointment.ends_at > now:
            raise AppError(
                "appointment_not_finished",
                "L'appuntamento non è ancora terminato.",
            )

        # 6. Save attendance and create the session if needed.
        has_present = False

        for participant in participants:
            attendance = attendances_by_id[participant.student_id]
            participant.attendance = attendance

            if attendance == "present":
                has_present = True

        session_id = None

        if has_present:
            appointment.status = "completed"

            study_session = StudySession(
                appointment_id=appointment.id,
                created_at=now,
                updated_at=now,
            )
            db.add(study_session)
            session_id = appointment.id
        else:
            appointment.status = "no_show"

        appointment.updated_by = actor.id
        appointment.updated_at = now
        appointment.outcome_updated_by = actor.id
        appointment.outcome_updated_at = now
        appointment.version += 1

        db.flush()

        # 7. Prepare the response.
        result = OutcomeRead(
            appointment_id=appointment.id,
            status=appointment.status,
            session_id=session_id,
            attendances=[
                AttendanceWrite(
                    student_id=participant.student_id,
                    status=participant.attendance,
                )
                for participant in participants
            ],
            appointment_version=appointment.version,
            outcome_updated_by=ActorRead.model_validate(actor),
            outcome_updated_at=now,
        )

    return result
