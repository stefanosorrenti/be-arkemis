from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Identity, Index, Integer, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.appointment import AppointmentStudent
    from app.models.catalog import ActivityType, Subject
    from app.models.study_session import StudySession
    from app.models.user import User


class Activity(Base):
    __tablename__ = "activities"
    __table_args__ = (
        UniqueConstraint("id", "session_id", name="uq_activities_id_session"),
        CheckConstraint("version >= 1", name="ck_activities_version"),
        CheckConstraint("char_length(description) BETWEEN 1 AND 5000", name="ck_activities_description_length"),
        CheckConstraint("btrim(description) <> ''", name="ck_activities_description_not_blank"),
        Index("ix_activities_session_id", "session_id"),
        Index("ix_activities_subject_id", "subject_id"),
        Index("ix_activities_activity_type_id", "activity_type_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    session_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sessions.appointment_id", name="fk_activities_session", ondelete="RESTRICT", onupdate="NO ACTION"))
    activity_type_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("activity_types.id", name="fk_activities_activity_type", ondelete="RESTRICT", onupdate="NO ACTION"))
    subject_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("subjects.id", name="fk_activities_subject", ondelete="RESTRICT", onupdate="NO ACTION"))
    description: Mapped[str] = mapped_column(Text)
    updated_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", name="fk_activities_updated_by", ondelete="RESTRICT", onupdate="NO ACTION"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    study_session: Mapped[StudySession] = relationship(back_populates="activities")
    activity_type: Mapped[ActivityType] = relationship(back_populates="activities")
    subject: Mapped[Subject] = relationship(back_populates="activities")
    updated_by_user: Mapped[User] = relationship(back_populates="updated_activities")
    student_links: Mapped[list[ActivityStudent]] = relationship(
        back_populates="activity", cascade="all, delete-orphan", passive_deletes=True
    )


class ActivityStudent(Base):
    __tablename__ = "activity_students"
    __table_args__ = (
        ForeignKeyConstraint(
            ["activity_id", "session_id"], ["activities.id", "activities.session_id"],
            name="fk_activity_students_activity_session", ondelete="CASCADE", onupdate="NO ACTION",
        ),
        ForeignKeyConstraint(
            ["session_id", "student_id"], ["appointment_students.appointment_id", "appointment_students.student_id"],
            name="fk_activity_students_participation", ondelete="RESTRICT", onupdate="NO ACTION",
        ),
        Index("ix_activity_students_session_student", "session_id", "student_id"),
        Index("ix_activity_students_student_activity", "student_id", "activity_id"),
    )

    activity_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    session_id: Mapped[int] = mapped_column(BigInteger)
    student_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)

    # Only this relationship writes session_id, copying it from the activity.
    activity: Mapped[Activity] = relationship(back_populates="student_links")
    # Read using BOTH FK columns. Set student_id explicitly when creating a link;
    # assigning this view-only relationship must never change session_id.
    participation: Mapped[AppointmentStudent] = relationship(
        back_populates="activity_links", viewonly=True
    )
