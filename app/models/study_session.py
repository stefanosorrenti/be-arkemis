from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.activity import Activity
    from app.models.appointment import Appointment


class StudySession(Base):
    __tablename__ = "sessions"

    appointment_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("appointments.id", name="fk_sessions_appointment", ondelete="RESTRICT", onupdate="NO ACTION"),
        primary_key=True, autoincrement=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    appointment: Mapped[Appointment] = relationship(back_populates="study_session")
    activities: Mapped[list[Activity]] = relationship(back_populates="study_session", passive_deletes="all")
