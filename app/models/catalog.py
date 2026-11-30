from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Identity, Index, Integer, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.activity import Activity
    from app.models.document import Document


class Subject(Base):
    __tablename__ = "subjects"
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="ck_subjects_name_not_blank"),
        CheckConstraint("name = btrim(name)", name="ck_subjects_name_trimmed"),
        CheckConstraint("version >= 1", name="ck_subjects_version"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    first_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    activities: Mapped[list[Activity]] = relationship(
        back_populates="subject", passive_deletes="all"
    )
    documents: Mapped[list[Document]] = relationship(back_populates="subject", passive_deletes="all")


Index("uq_subjects_name_lower", func.lower(Subject.name), unique=True)


class ActivityType(Base):
    __tablename__ = "activity_types"
    __table_args__ = (
        CheckConstraint("btrim(name) <> ''", name="ck_activity_types_name_not_blank"),
        CheckConstraint("name = btrim(name)", name="ck_activity_types_name_trimmed"),
        CheckConstraint("version >= 1", name="ck_activity_types_version"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    first_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    activities: Mapped[list[Activity]] = relationship(
        back_populates="activity_type", passive_deletes="all"
    )


Index("uq_activity_types_name_lower", func.lower(ActivityType.name), unique=True)
