import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import AdvisorStatus


class AdvisorStatusFilter(str, Enum):
    """API-selectable statuses for GET endpoints.

    Archived is intentionally omitted — it is an internal-only operational
    value that is never returned by any GET endpoint and cannot be requested
    via the API.
    """

    ACTIVE = "Active"
    INACTIVE = "Inactive"


class AdvisorBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    firm_id: uuid.UUID
    practice_id: Optional[uuid.UUID] = None
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    title: Optional[str] = Field(default=None, max_length=150)
    crd_number: Optional[str] = Field(default=None, max_length=50)
    bio: Optional[str] = None


class AdvisorCreate(AdvisorBase):
    status: AdvisorStatusFilter = AdvisorStatusFilter.ACTIVE


class AdvisorUpdate(AdvisorBase):
    status: AdvisorStatusFilter = AdvisorStatusFilter.ACTIVE


class AdvisorRead(AdvisorBase):
    id: uuid.UUID
    status: AdvisorStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)
