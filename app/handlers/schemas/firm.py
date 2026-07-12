import uuid
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.handlers.schemas.address import AddressCreate, AddressRead
from app.models.enums import FirmStatus, FirmType


class FirmStatusFilter(str, Enum):
    """API-selectable statuses for GET endpoints.

    Archived is intentionally omitted — it is an internal-only operational
    value that is never returned by any GET endpoint and cannot be requested
    via the API.
    """

    ACTIVE = "Active"
    INACTIVE = "Inactive"


class FirmBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=255)
    legal_name: Optional[str] = Field(default=None, max_length=255)
    firm_type: Optional[FirmType] = None
    crd_number: Optional[str] = Field(default=None, max_length=50)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    website: Optional[str] = Field(default=None, max_length=255)
    aum: Optional[Decimal] = Field(default=None, ge=0, max_digits=19, decimal_places=4)


class FirmCreate(FirmBase):
    status: FirmStatusFilter = FirmStatusFilter.ACTIVE
    address: AddressCreate


class FirmUpdate(FirmBase):
    status: FirmStatusFilter = FirmStatusFilter.ACTIVE
    address: AddressCreate


class FirmRead(FirmBase):
    id: uuid.UUID
    status: FirmStatus
    address: AddressRead
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
