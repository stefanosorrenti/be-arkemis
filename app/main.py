import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import configure_mappers

import app.models
from app.api.error_handlers import validation_error_handler
from app.api.v1.router import router as api_router
from app.core import config


# Configure application logs.
logging.basicConfig(level=config.LOG_LEVEL)
# Keep request URLs out of logs, even when the CLI reconfigures logging.
logging.getLogger("uvicorn.access").addFilter(lambda record: False)


# Check the relationships between the imported models.
configure_mappers()

# Create the application.
app = FastAPI(title="Arkemis API", version="0.1.0")

app.add_exception_handler(
    RequestValidationError,
    validation_error_handler,
)

# Configure browser access.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Expected-Version",
        "X-Expected-Appointment-Version",
    ],
    expose_headers=["X-Resource-Version", "X-Appointment-Version"],
)

app.include_router(api_router)
