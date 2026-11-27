"""FastAPI entry point. Domain routers will be added in subsequent steps."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import load_settings


settings = load_settings()
logging.basicConfig(level=settings.log_level)

app = FastAPI(title="Arkemis API", version="0.1.0")
app.state.settings = settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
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
