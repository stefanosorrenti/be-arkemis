from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, Index, Integer, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.appointment import AppointmentStudent
    from app.models.document import DocumentStudent
    from app.models.user import User


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("btrim(first_name) <> ''", name="ck_students_first_name_not_blank"),
        CheckConstraint("btrim(last_name) <> ''", name="ck_students_last_name_not_blank"),
        CheckConstraint("btrim(study_track) <> ''", name="ck_students_study_track_not_blank"),
        CheckConstraint("btrim(school_class) <> ''", name="ck_students_school_class_not_blank"),
        CheckConstraint("version >= 1", name="ck_students_version"),
        Index("ix_students_name", "last_name", "first_name"),
        Index("ix_students_educator_id", "educator_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    study_track: Mapped[str] = mapped_column(String(150))
    school_class: Mapped[str] = mapped_column(String(30))
    educator_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", name="fk_students_educator", ondelete="RESTRICT", onupdate="NO ACTION"))
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    educator: Mapped[User] = relationship(back_populates="students")
    participations: Mapped[list[AppointmentStudent]] = relationship(
        back_populates="student", passive_deletes="all"
    )
    document_links: Mapped[list[DocumentStudent]] = relationship(
        back_populates="student", passive_deletes="all"
    )
