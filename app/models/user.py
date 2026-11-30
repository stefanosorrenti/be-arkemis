from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Identity, Integer, String, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.activity import Activity
    from app.models.appointment import Appointment
    from app.models.auth_session import AuthSession
    from app.models.document import Document
    from app.models.student import Student


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("btrim(first_name) <> ''", name="ck_users_first_name_not_blank"),
        CheckConstraint("btrim(last_name) <> ''", name="ck_users_last_name_not_blank"),
        CheckConstraint("btrim(email) <> ''", name="ck_users_email_not_blank"),
        CheckConstraint("btrim(password_hash) <> ''", name="ck_users_password_hash_not_blank"),
        CheckConstraint("role IN ('educator', 'pedagogist')", name="ck_users_role"),
        CheckConstraint("token_version >= 0", name="ck_users_token_version"),
        CheckConstraint("version >= 1", name="ck_users_version"),
        CheckConstraint("email = lower(btrim(email))", name="ck_users_email_normalized"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    token_version: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    # No ORM delete cascade: PostgreSQL must protect all historical references.
    students: Mapped[list[Student]] = relationship(back_populates="educator", passive_deletes="all")
    appointments: Mapped[list[Appointment]] = relationship(
        back_populates="educator", foreign_keys="Appointment.educator_id", passive_deletes="all"
    )
    updated_appointments: Mapped[list[Appointment]] = relationship(
        back_populates="updated_by_user", foreign_keys="Appointment.updated_by", passive_deletes="all"
    )
    outcome_appointments: Mapped[list[Appointment]] = relationship(
        back_populates="outcome_updated_by_user", foreign_keys="Appointment.outcome_updated_by",
        passive_deletes="all",
    )
    updated_activities: Mapped[list[Activity]] = relationship(
        back_populates="updated_by_user", passive_deletes="all"
    )
    documents: Mapped[list[Document]] = relationship(back_populates="uploader", passive_deletes="all")
    auth_sessions: Mapped[list[AuthSession]] = relationship(back_populates="user", passive_deletes="all")
