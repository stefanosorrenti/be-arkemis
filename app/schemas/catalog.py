from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)


class CatalogCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ]


class CatalogUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ] | None = None

    is_active: bool | None = Field(default=None, strict=True)

    @model_validator(mode="after")
    def check_changes(self) -> Self:
        changes = self.model_dump(exclude_unset=True)

        if not changes:
            raise ValueError("Invia almeno un campo da modificare.")

        if None in changes.values():
            raise ValueError("I campi inviati non possono essere null.")

        return self


class CatalogRead(BaseModel):
    id: int
    name: str
    is_active: bool
    first_used_at: datetime | None
    can_delete: bool
    created_at: datetime
    updated_at: datetime
    version: int


class CatalogListParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    state: Literal["active", "inactive", "all"] = "active"
