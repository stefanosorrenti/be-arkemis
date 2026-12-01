from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.dependencies import require_educator
from app.core.errors import AppError
from app.db.session import get_db
from app.schemas.student import StudentCreate, StudentRead
from app.services import student as student_service


router = APIRouter(tags=["students"])


@router.post("/students", response_model=StudentRead, status_code=201)
def create_student(
    data: StudentCreate,
    response: Response,
    identity: dict = Depends(require_educator),
    db: Session = Depends(get_db),
):
    try:
        result = student_service.create_student(db, data, identity)
    except PermissionError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except AppError as exc:
        if exc.code == "forbidden":
            raise HTTPException(
                status_code=403,
                detail=exc.message,
            )

        if exc.code == "not_found":
            raise HTTPException(
                status_code=404,
                detail=exc.message,
            )

        if exc.code in ("invalid_educator", "inactive_resource"):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result
