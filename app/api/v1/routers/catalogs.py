from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_user,
    get_expected_version,
    require_educator,
)
from app.core.errors import AppError
from app.db.session import get_db
from app.schemas.catalog import (
    CatalogCreate,
    CatalogListParams,
    CatalogRead,
    CatalogUpdate,
)
from app.schemas.common import Page
from app.services import catalogs as catalog_service


router = APIRouter(tags=["catalogs"])


@router.post("/subjects", response_model=CatalogRead, status_code=201)
def create_subject(
    data: CatalogCreate,
    response: Response,
    identity: dict = Depends(require_educator),
    db: Session = Depends(get_db),
):
    try:
        result = catalog_service.create_subject(db, data, identity)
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

        if exc.code == "duplicate_catalog_name":
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result


@router.post("/activity-types", response_model=CatalogRead, status_code=201)
def create_activity_type(
    data: CatalogCreate,
    response: Response,
    identity: dict = Depends(require_educator),
    db: Session = Depends(get_db),
):
    try:
        result = catalog_service.create_activity_type(db, data, identity)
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

        if exc.code == "duplicate_catalog_name":
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result


@router.patch("/subjects/{subject_id}", response_model=CatalogRead)
def update_subject(
    data: CatalogUpdate,
    response: Response,
    subject_id: int = Path(gt=0, le=2**63 - 1),
    identity: dict = Depends(require_educator),
    expected_version: int = Depends(get_expected_version),
    db: Session = Depends(get_db),
):
    try:
        result = catalog_service.update_subject(
            db,
            subject_id,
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

        if exc.code in ("stale_version", "duplicate_catalog_name"):
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result


@router.get(
    "/subjects",
    response_model=Page[CatalogRead],
    dependencies=[Depends(get_current_user)],
)
def list_subjects(
    params: CatalogListParams = Query(),
    db: Session = Depends(get_db),
):
    return catalog_service.list_subjects(db, params)


@router.get(
    "/activity-types",
    response_model=Page[CatalogRead],
    dependencies=[Depends(get_current_user)],
)
def list_activity_types(
    params: CatalogListParams = Query(),
    db: Session = Depends(get_db),
):
    return catalog_service.list_activity_types(db, params)
