from datetime import datetime, timedelta, timezone
from typing import Annotated, Literal, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    model_validator,
)

from app.schemas.user import ActorRead, EducatorRead


def check_datetime_input(value: object) -> object:
    if not isinstance(value, (str, datetime)):
        raise ValueError("Invia una data ISO 8601 con fuso orario.")

    return value


class AppointmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    educator_id: int = Field(strict=True, gt=0, le=2**63 - 1)
    starts_at: Annotated[
        AwareDatetime,
        BeforeValidator(check_datetime_input),
    ]
    duration_minutes: int = Field(strict=True, ge=15, le=480)
    student_ids: list[
        Annotated[int, Field(strict=True, gt=0, le=2**63 - 1)]
    ] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def check_appointment(self) -> Self:
        if len(self.student_ids) != len(set(self.student_ids)):
            raise ValueError("I ragazzi non possono essere duplicati.")

        try:
            starts_at = self.starts_at.astimezone(timezone.utc)
            starts_at + timedelta(minutes=self.duration_minutes)
        except OverflowError:
            raise ValueError("L'intervallo dell'appuntamento non è valido.")

        self.starts_at = starts_at
        return self


class ParticipantRead(BaseModel):
    student_id: int
    first_name: str
    last_name: str
    attendance: Literal["present", "absent"] | None


class AppointmentRead(BaseModel):
    id: int
    educator: EducatorRead
    starts_at: datetime
    ends_at: datetime
    duration_minutes: int
    status: Literal["scheduled", "completed", "cancelled", "no_show"]
    cancelled_at: datetime | None
    session_id: int | None
    participants: list[ParticipantRead]
    created_at: datetime
    updated_at: datetime
    updated_by: ActorRead
    outcome_updated_by: ActorRead | None
    outcome_updated_at: datetime | None
    version: int
