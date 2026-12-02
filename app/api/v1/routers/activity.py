from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_user,
    get_expected_appointment_version,
    get_expected_version,
    require_educator,
)
from app.core.errors import AppError
from app.db.session import get_db
from app.schemas.activity import (
    ActivityCreate,
    ActivityListParams,
    ActivityRead,
)
from app.schemas.common import Page
from app.services import activity as activity_service


router = APIRouter(tags=["activities"])


@router.post(
    "/sessions/{session_id}/activities",
    response_model=ActivityRead,
    status_code=201,
)
def create_activity(
    data: ActivityCreate,
    response: Response,
    session_id: int = Path(gt=0, le=2**63 - 1),
    identity: dict = Depends(require_educator),
    expected_appointment_version: int = Depends(
        get_expected_appointment_version
    ),
    db: Session = Depends(get_db),
):
    try:
        result = activity_service.create_activity(
            db,
            session_id,
            data,
            expected_appointment_version,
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
            "invalid_appointment_state",
            "invalid_activity_participant",
            "inactive_resource",
        ):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    response.headers["X-Appointment-Version"] = str(
        result.appointment_version
    )
    return result


@router.get(
    "/activities",
    response_model=Page[ActivityRead],
    dependencies=[Depends(get_current_user)],
)
def list_activities(
    params: ActivityListParams = Query(),
    db: Session = Depends(get_db),
):
    return activity_service.list_activities(db, params)


@router.delete(
    "/activities/{activity_id}",
    status_code=204,
)
def delete_activity(
    activity_id: int = Path(gt=0, le=2**63 - 1),
    identity: dict = Depends(require_educator),
    expected_version: int = Depends(get_expected_version),
    expected_appointment_version: int = Depends(
        get_expected_appointment_version
    ),
    db: Session = Depends(get_db),
):
    try:
        appointment_version = activity_service.delete_activity(
            db,
            activity_id,
            expected_version,
            expected_appointment_version,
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

        if exc.code == "stale_version":
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    return Response(
        status_code=204,
        headers={
            "X-Appointment-Version": str(appointment_version),
        },
    )
