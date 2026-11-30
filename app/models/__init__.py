"""Import all mapped classes before querying to resolve every relationship."""

from app.models.activity import Activity, ActivityStudent
from app.models.appointment import Appointment, AppointmentStudent
from app.models.auth_session import AuthSession
from app.models.catalog import ActivityType, Subject
from app.models.document import Document, DocumentStudent
from app.models.student import Student
from app.models.study_session import StudySession
from app.models.user import User

__all__ = [
    "Activity", "ActivityStudent", "ActivityType", "Appointment",
    "AppointmentStudent", "AuthSession", "Document", "DocumentStudent",
    "Student", "StudySession", "Subject", "User",
]
