from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.errors import AppError
from app.models import Appointment, AppointmentStudent, AuthSession, Student, User
from app.schemas.common import Page
from app.schemas.student import StudentCreate, StudentListParams, StudentRead
from app.schemas.user import EducatorRead
from app.services.auth_checks import check_actor, check_auth_session


def _student_read(student: Student, educator: User) -> StudentRead:
    return StudentRead(
        id=student.id,
        first_name=student.first_name,
        last_name=student.last_name,
        study_track=student.study_track,
        school_class=student.school_class,
        educator=EducatorRead.model_validate(educator),
        is_archived=student.archived_at is not None,
        archived_at=student.archived_at,
        created_at=student.created_at,
        updated_at=student.updated_at,
        version=student.version,
    )


def check_assigned_educator(educator: User | None) -> None:
    if educator is None:
        raise AppError(
            "not_found",
            "Educatore non trovato.",
        )

    if educator.role != "educator":
        raise AppError(
            "invalid_educator",
            "L'account selezionato non è un educatore.",
        )

    if not educator.is_active:
        raise AppError(
            "inactive_resource",
            "L'educatore selezionato non è attivo.",
        )


def check_student_can_be_archived(
    db: Session,
    student_id: int,
    now: datetime,
) -> None:
    pending_appointment = db.scalar(
        select(Appointment.id)
        .join(
            AppointmentStudent,
            AppointmentStudent.appointment_id == Appointment.id,
        )
        .where(
            AppointmentStudent.student_id == student_id,
            Appointment.status == "scheduled",
            Appointment.ends_at > now,
        )
        .limit(1)
    )

    if pending_appointment is not None:
        raise AppError(
            "pending_appointments",
            "Il ragazzo ha appuntamenti futuri o in corso.",
        )


def create_student(
    db: Session,
    data: StudentCreate,
    identity: dict,
) -> StudentRead:
    with db.begin():
        users = {}

        for user_id in sorted({identity["user_id"], data.educator_id}):
            users[user_id] = db.get(
                User,
                user_id,
                with_for_update=True,
            )

        actor = users[identity["user_id"]]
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

        educator = users[data.educator_id]
        check_assigned_educator(educator)

        student = Student(
            first_name=data.first_name,
            last_name=data.last_name,
            study_track=data.study_track,
            school_class=data.school_class,
            educator_id=educator.id,
        )

        db.add(student)
        db.flush()

        result = _student_read(student, educator)

    return result


def list_students(
    db: Session,
    params: StudentListParams,
) -> Page[StudentRead]:
    filters = []

    if params.state == "active":
        filters.append(Student.archived_at.is_(None))
    elif params.state == "archived":
        filters.append(Student.archived_at.is_not(None))

    if params.q is not None:
        full_name = Student.first_name + " " + Student.last_name
        filters.append(
            full_name.icontains(params.q, autoescape=True)
        )

    with db.begin():
        total = db.scalar(
            select(func.count()).select_from(Student).where(*filters)
        )

        students = db.scalars(
            select(Student)
            .options(joinedload(Student.educator))
            .where(*filters)
            .order_by(Student.last_name, Student.first_name, Student.id)
            .limit(params.limit)
            .offset(params.offset)
        ).all()

        result = Page[StudentRead](
            items=[
                _student_read(student, student.educator)
                for student in students
            ],
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    return result


def get_student(
    db: Session,
    student_id: int,
) -> StudentRead:
    with db.begin():
        student = db.scalar(
            select(Student)
            .options(joinedload(Student.educator))
            .where(Student.id == student_id)
        )

        if student is None:
            raise AppError(
                "not_found",
                "Ragazzo non trovato.",
            )

        result = _student_read(student, student.educator)

    return result
