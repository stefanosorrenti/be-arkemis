from datetime import datetime
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.schemas.user import ActorRead, EducatorRead


class ActivityCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject_id: int = Field(strict=True, gt=0, le=2**63 - 1)
    activity_type_id: int = Field(strict=True, gt=0, le=2**63 - 1)
    description: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=5000,
        ),
    ]
    student_ids: list[
        Annotated[int, Field(strict=True, gt=0, le=2**63 - 1)]
    ] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def check_students(self) -> Self:
        if len(self.student_ids) != len(set(self.student_ids)):
            raise ValueError("I ragazzi non possono essere duplicati.")

        return self


class ActivityCatalogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    is_active: bool


class ActivityStudentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str


class ActivityRead(BaseModel):
    id: int
    session_id: int
    appointment_starts_at: datetime
    educator: EducatorRead
    subject: ActivityCatalogRead
    activity_type: ActivityCatalogRead
    description: str
    students: list[ActivityStudentRead]
    created_at: datetime
    updated_at: datetime
    updated_by: ActorRead
    version: int
    appointment_version: int


class ActivityListParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    student_id: int | None = Field(
        default=None,
        gt=0,
        le=2**63 - 1,
    )
    session_id: int | None = Field(
        default=None,
        gt=0,
        le=2**63 - 1,
    )
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
