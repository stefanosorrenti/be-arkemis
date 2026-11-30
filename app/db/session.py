from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core import config


# Prepare one shared engine; connections open only when a query needs them.
engine = create_engine(
    config.DATABASE_URL,
    isolation_level="READ COMMITTED",
    pool_pre_ping=True,
    echo=False,
    hide_parameters=True,
    connect_args={"connect_timeout": 5, "options": "-c timezone=UTC"},
)


def get_db():
    """Provide a separate session and close it after the request."""
    with Session(engine, autoflush=False, expire_on_commit=False) as db:
        yield db
