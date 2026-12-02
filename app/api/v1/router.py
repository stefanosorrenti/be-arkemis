from fastapi import APIRouter

from app.api.v1.routers.activity import router as activity_router
from app.api.v1.routers.appointment import router as appointment_router
from app.api.v1.routers.auth import router as auth_router
from app.api.v1.routers.catalogs import router as catalog_router
from app.api.v1.routers.student import router as student_router
from app.api.v1.routers.user import router as user_router


router = APIRouter(prefix="/api/v1")
router.include_router(auth_router)
router.include_router(user_router)
router.include_router(student_router)
router.include_router(catalog_router)
router.include_router(appointment_router)
router.include_router(activity_router)
