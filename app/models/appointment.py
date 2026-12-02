from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, Index, Integer, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ExcludeConstraint

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.activity import ActivityStudent
    from app.models.student import Student
    from app.models.study_session import StudySession
    from app.models.user import User


class Appointment(Base):
    __tablename__ = "appointments"
    __table_args__ = (
        CheckConstraint("status IN ('scheduled', 'completed', 'cancelled', 'no_show')", name="ck_appointments_status"),
        CheckConstraint("version >= 1", name="ck_appointments_version"),
        CheckConstraint("isfinite(starts_at) AND isfinite(ends_at)", name="ck_appointments_finite"),
        CheckConstraint("ends_at > starts_at", name="ck_appointments_time_order"),
        CheckConstraint(
            "ends_at - starts_at BETWEEN INTERVAL '15 minutes' AND INTERVAL '480 minutes'",
            name="ck_appointments_duration",
        ),
        CheckConstraint("mod(extract(epoch FROM (ends_at - starts_at)), 60) = 0", name="ck_appointments_whole_minutes"),
        CheckConstraint("(status = 'cancelled') = (cancelled_at IS NOT NULL)", name="ck_appointments_cancellation"),
        CheckConstraint(
            "(status IN ('completed', 'no_show') AND outcome_updated_by IS NOT NULL AND outcome_updated_at IS NOT NULL)"
            " OR (status IN ('scheduled', 'cancelled') AND outcome_updated_by IS NULL AND outcome_updated_at IS NULL)",
            name="ck_appointments_outcome",
        ),
        ExcludeConstraint(
            ("educator_id", "="), (text("tstzrange(starts_at, ends_at, '[)')"), "&&"),
            where=text("status <> 'cancelled'"), using="gist", name="ex_appointments_educator_time",
        ),
        Index("ix_appointments_starts_at", "starts_at"),
        Index("ix_appointments_educator_start", "educator_id", "starts_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    educator_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", name="fk_appointments_educator", ondelete="RESTRICT", onupdate="NO ACTION"))
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), server_default=text("'scheduled'"))
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("NULL"))
    updated_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", name="fk_appointments_updated_by", ondelete="RESTRICT", onupdate="NO ACTION"))
    outcome_updated_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id", name="fk_appointments_outcome_updated_by", ondelete="RESTRICT", onupdate="NO ACTION"), server_default=text("NULL")
    )
    outcome_updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=text("NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    educator: Mapped[User] = relationship(back_populates="appointments", foreign_keys=[educator_id])
    updated_by_user: Mapped[User] = relationship(back_populates="updated_appointments", foreign_keys=[updated_by])
    outcome_updated_by_user: Mapped[User | None] = relationship(
        back_populates="outcome_appointments", foreign_keys=[outcome_updated_by]
    )
    participants: Mapped[list[AppointmentStudent]] = relationship(
        back_populates="appointment", passive_deletes="all"
    )
    study_session: Mapped[StudySession | None] = relationship(
        back_populates="appointment", passive_deletes="all"
    )

    @property
    def duration_minutes(self) -> int:
        duration = self.ends_at - self.starts_at
        return int(duration.total_seconds() // 60)

    @property
    def session_id(self) -> int | None:
        if self.study_session is None:
            return None

        return self.study_session.appointment_id


class AppointmentStudent(Base):
    __tablename__ = "appointment_students"
    __table_args__ = (
        CheckConstraint("attendance IN ('present', 'absent')", name="ck_appointment_students_attendance"),
        Index("ix_appointment_students_student_appointment", "student_id", "appointment_id"),
    )

    appointment_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("appointments.id", name="fk_appointment_students_appointment", ondelete="RESTRICT", onupdate="NO ACTION"),
        primary_key=True, autoincrement=False,
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id", name="fk_appointment_students_student", ondelete="RESTRICT", onupdate="NO ACTION"),
        primary_key=True, autoincrement=False,
    )
    attendance: Mapped[str | None] = mapped_column(String(10), server_default=text("NULL"))

    appointment: Mapped[Appointment] = relationship(back_populates="participants")
    student: Mapped[Student] = relationship(back_populates="participations")
    activity_links: Mapped[list[ActivityStudent]] = relationship(
        back_populates="participation", viewonly=True
    )
