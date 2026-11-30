from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for models describing the existing database tables."""

    # Match the primary key names already defined in sql/init.sql.
    metadata = MetaData(naming_convention={"pk": "pk_%(table_name)s"})
