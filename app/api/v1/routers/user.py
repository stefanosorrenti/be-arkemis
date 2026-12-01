from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_pedagogist
from app.db.session import get_db
from app.schemas.common import Page
from app.schemas.user import EducatorRead, UserListParams, UserRead
from app.services import user as user_service


router = APIRouter(tags=["users"])


@router.get(
    "/users",
    response_model=Page[UserRead],
    dependencies=[Depends(require_pedagogist)],
)
def list_users(
    params: UserListParams = Query(),
    db: Session = Depends(get_db),
):
    return user_service.list_users(db, params)


@router.get(
    "/educators",
    response_model=Page[EducatorRead],
    dependencies=[Depends(get_current_user)],
)
def list_educators(
    params: UserListParams = Query(),
    db: Session = Depends(get_db),
):
    return user_service.list_educators(db, params)
