from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.auth import LoginRequest, TokenRead
from app.schemas.user import UserRead
from app.services import auth as auth_service


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenRead)
def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    try:
        result = auth_service.login(db, data.email, data.password)
    except PermissionError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    response.headers["Cache-Control"] = "no-store"
    return result


@router.get("/me", response_model=UserRead)
def get_profile(
    identity: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return auth_service.get_profile(db, identity)
    except PermissionError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


@router.post("/logout", status_code=204)
def logout(
    identity: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        auth_service.logout(db, identity)
    except PermissionError as exc:
        raise HTTPException(
            status_code=401,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    return Response(status_code=204)
