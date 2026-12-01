from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import AuthSession, Student, User
from app.schemas.student import StudentCreate, StudentRead
from app.schemas.user import EducatorRead
from app.services.auth_checks import check_actor, check_auth_session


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

        student = Student(
            first_name=data.first_name,
            last_name=data.last_name,
            study_track=data.study_track,
            school_class=data.school_class,
            educator_id=educator.id,
        )

        db.add(student)
        db.flush()

        result = StudentRead(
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

    return result
