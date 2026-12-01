from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_pedagogist
from app.core.errors import AppError
from app.db.session import get_db
from app.schemas.common import Page
from app.schemas.user import (
    EducatorCreate,
    EducatorRead,
    UserListParams,
    UserRead,
)
from app.services import user as user_service


router = APIRouter(tags=["users"])


@router.post("/users", response_model=UserRead, status_code=201)
def create_educator(
    data: EducatorCreate,
    response: Response,
    identity: dict = Depends(require_pedagogist),
    db: Session = Depends(get_db),
):
    try:
        result = user_service.create_educator(db, data, identity)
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

        if exc.code == "email_already_exists":
            raise HTTPException(
                status_code=409,
                detail=exc.message,
            )

        raise

    response.headers["X-Resource-Version"] = str(result.version)
    return result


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
