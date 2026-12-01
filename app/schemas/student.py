from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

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
