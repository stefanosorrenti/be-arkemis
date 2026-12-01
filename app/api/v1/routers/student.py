from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_user,
    get_expected_version,
    require_educator,
)
from app.core.errors import AppError
from app.db.session import get_db
from app.schemas.common import Page
from app.schemas.student import (
    StudentCreate,
    StudentListParams,
    StudentRead,
    StudentUpdate,
)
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


@router.patch("/students/{student_id}", response_model=StudentRead)
def update_student(
    student_id: int,
    data: StudentUpdate,
    response: Response,
    identity: dict = Depends(require_educator),
    expected_version: int = Depends(get_expected_version),
    db: Session = Depends(get_db),
):
    try:
        result = student_service.update_student(
            db,
            student_id,
            data,
            expected_version,
            identity,
        )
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

        if exc.code in (
            "stale_version",
            "invalid_educator",
            "inactive_resource",
            "pending_appointments",
        ):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result


@router.get(
    "/students",
    response_model=Page[StudentRead],
    dependencies=[Depends(get_current_user)],
)
def list_students(
    params: StudentListParams = Query(),
    db: Session = Depends(get_db),
):
    return student_service.list_students(db, params)


@router.get(
    "/students/{student_id}",
    response_model=StudentRead,
    dependencies=[Depends(get_current_user)],
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
):
    try:
        return student_service.get_student(db, student_id)
    except AppError as exc:
        if exc.code == "not_found":
            raise HTTPException(
                status_code=404,
                detail=exc.message,
            )

        raise
