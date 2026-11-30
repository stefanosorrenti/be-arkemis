from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: EmailStr
    role: Literal["educator", "pedagogist"]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    version: int
