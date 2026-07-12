import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import USState


class AddressBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    line1: str = Field(min_length=1, max_length=255)
    line2: Optional[str] = Field(default=None, max_length=255)
    city: str = Field(min_length=1, max_length=120)
    state: USState
    postal_code: str = Field(pattern=r"^\d{5}(-\d{4})?$")
    country: str = Field(default="US", pattern=r"^US$")


class AddressCreate(AddressBase):
    pass


class AddressRead(AddressBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
