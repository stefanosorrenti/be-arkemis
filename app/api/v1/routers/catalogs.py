from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.catalog import CatalogListParams, CatalogRead
from app.schemas.common import Page
from app.services import catalogs as catalog_service


router = APIRouter(tags=["catalogs"])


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
