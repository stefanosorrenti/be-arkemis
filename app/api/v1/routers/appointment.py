from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_user,
    get_expected_version,
    require_educator,
)
from app.core.errors import AppError
from app.db.session import get_db
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentListParams,
    AppointmentRead,
    OutcomeRead,
    OutcomeWrite,
)
from app.schemas.common import Page
from app.services import appointment as appointment_service


router = APIRouter(tags=["appointments"])


@router.post(
    "/appointments",
    response_model=AppointmentRead,
    status_code=201,
)
def create_appointment(
    data: AppointmentCreate,
    response: Response,
    identity: dict = Depends(require_educator),
    db: Session = Depends(get_db),
):
    try:
        result = appointment_service.create_appointment(db, data, identity)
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
            "invalid_educator",
            "inactive_resource",
            "appointment_overlap",
        ):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result


@router.get(
    "/appointments",
    response_model=Page[AppointmentRead],
    dependencies=[Depends(get_current_user)],
)
def list_appointments(
    params: AppointmentListParams = Query(),
    db: Session = Depends(get_db),
):
    return appointment_service.list_appointments(db, params)


@router.get(
    "/appointments/{appointment_id}",
    response_model=AppointmentRead,
    dependencies=[Depends(get_current_user)],
)
def get_appointment(
    appointment_id: int = Path(gt=0, le=2**63 - 1),
    db: Session = Depends(get_db),
):
    try:
        return appointment_service.get_appointment(db, appointment_id)
    except AppError as exc:
        if exc.code == "not_found":
            raise HTTPException(
                status_code=404,
                detail=exc.message,
            )

        raise


@router.put(
    "/appointments/{appointment_id}/cancellation",
    response_model=AppointmentRead,
    status_code=201,
)
def cancel_appointment(
    response: Response,
    appointment_id: int = Path(gt=0, le=2**63 - 1),
    identity: dict = Depends(require_educator),
    expected_version: int = Depends(get_expected_version),
    db: Session = Depends(get_db),
):
    try:
        result, changed = appointment_service.cancel_appointment(
            db,
            appointment_id,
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

        if exc.code in ("stale_version", "invalid_appointment_state"):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    if not changed:
        response.status_code = 200

    response.headers["X-Resource-Version"] = str(result.version)
    return result


@router.put(
    "/appointments/{appointment_id}/outcome",
    response_model=OutcomeRead,
    status_code=201,
)
def record_outcome(
    data: OutcomeWrite,
    response: Response,
    appointment_id: int = Path(gt=0, le=2**63 - 1),
    identity: dict = Depends(require_educator),
    expected_version: int = Depends(get_expected_version),
    db: Session = Depends(get_db),
):
    try:
        result = appointment_service.record_outcome(
            db,
            appointment_id,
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

        if exc.code == "validation_error":
            raise HTTPException(
                status_code=422,
                detail=exc.message,
            )

        if exc.code in (
            "stale_version",
            "invalid_appointment_state",
            "appointment_not_finished",
        ):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(
        result.appointment_version
    )
    return result
