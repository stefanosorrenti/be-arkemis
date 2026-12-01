from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.schemas.user import EducatorRead


class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ]
    last_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ]
    study_track: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=150),
    ]
    school_class: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=30),
    ]
    educator_id: int = Field(strict=True, gt=0, le=2**63 - 1)


class StudentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ] | None = None

    last_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ] | None = None

    study_track: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=150),
    ] | None = None

    school_class: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=30),
    ] | None = None

    educator_id: int | None = Field(
        default=None,
        strict=True,
        gt=0,
        le=2**63 - 1,
    )

    is_archived: bool | None = Field(default=None, strict=True)

    @model_validator(mode="after")
    def check_changes(self) -> Self:
        changes = self.model_dump(exclude_unset=True)

        if not changes:
            raise ValueError("Invia almeno un campo da modificare.")

        if None in changes.values():
            raise ValueError("I campi inviati non possono essere null.")

        return self


class StudentRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    study_track: str
    school_class: str
    educator: EducatorRead
    is_archived: bool
    archived_at: datetime | None
    created_at: datetime
    updated_at: datetime
    version: int


class StudentListParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    state: Literal["active", "archived", "all"] = "active"
    q: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ] | None = None
