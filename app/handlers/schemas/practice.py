import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.handlers.schemas.address import AddressCreate, AddressRead
from app.models.enums import PracticeStatus


class PracticeStatusFilter(str, Enum):
    """API-selectable statuses for GET endpoints.

    Archived is intentionally omitted — it is an internal-only operational
    value that is never returned by any GET endpoint and cannot be requested
    via the API.
    """

    ACTIVE = "Active"
    INACTIVE = "Inactive"


class PracticeBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    firm_id: uuid.UUID
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)


class PracticeCreate(PracticeBase):
    status: PracticeStatusFilter = PracticeStatusFilter.ACTIVE
    office_address: Optional[AddressCreate] = None


class PracticeUpdate(PracticeBase):
    status: PracticeStatusFilter = PracticeStatusFilter.ACTIVE
    office_address: Optional[AddressCreate] = None


class PracticeRead(PracticeBase):
    id: uuid.UUID
    status: PracticeStatus
    office_address: Optional[AddressRead] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
