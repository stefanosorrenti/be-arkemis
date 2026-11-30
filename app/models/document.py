from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Identity, Index, Integer, String, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.catalog import Subject
    from app.models.student import Student
    from app.models.user import User


class Document(Base):
    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint("btrim(original_filename) <> ''", name="ck_documents_original_filename_not_blank"),
        CheckConstraint("btrim(storage_key) <> ''", name="ck_documents_storage_key_not_blank"),
        CheckConstraint("content_type = 'application/pdf'", name="ck_documents_content_type"),
        CheckConstraint("size_bytes > 0 AND size_bytes <= 10000000", name="ck_documents_size_bytes"),
        CheckConstraint("version >= 1", name="ck_documents_version"),
        UniqueConstraint("storage_key", name="uq_documents_storage_key"),
        Index("ix_documents_uploaded_by", "uploaded_by"),
        Index("ix_documents_subject_id", "subject_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    original_filename: Mapped[str] = mapped_column(String(255))
    storage_key: Mapped[str] = mapped_column(Text)
    content_type: Mapped[str] = mapped_column(String(50), server_default=text("'application/pdf'"))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    uploaded_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", name="fk_documents_uploaded_by", ondelete="RESTRICT", onupdate="NO ACTION"))
    subject_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("subjects.id", name="fk_documents_subject", ondelete="RESTRICT", onupdate="NO ACTION"), server_default=text("NULL")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    uploader: Mapped[User] = relationship(back_populates="documents")
    subject: Mapped[Subject | None] = relationship(back_populates="documents")
    student_links: Mapped[list[DocumentStudent]] = relationship(
        back_populates="document", cascade="all, delete-orphan", passive_deletes=True
    )


class DocumentStudent(Base):
    __tablename__ = "document_students"

    document_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("documents.id", name="fk_document_students_document", ondelete="CASCADE", onupdate="NO ACTION"),
        primary_key=True, autoincrement=False,
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id", name="fk_document_students_student", ondelete="RESTRICT", onupdate="NO ACTION"),
        primary_key=True, autoincrement=False,
    )
    __table_args__ = (Index("ix_document_students_student_document", "student_id", "document_id"),)

    document: Mapped[Document] = relationship(back_populates="student_links")
    student: Mapped[Student] = relationship(back_populates="document_links")
