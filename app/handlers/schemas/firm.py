import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel

from app.models.enums import FirmStatus, FirmType


class FirmBase(BaseModel):
    name: str
    legal_name: Optional[str] = None
    firm_type: Optional[FirmType] = None
    crd_number: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    aum: Optional[Decimal] = None


class FirmCreate(FirmBase):
    status: FirmStatus = FirmStatus.ACTIVE


class FirmUpdate(BaseModel):
    name: Optional[str] = None
    legal_name: Optional[str] = None
    firm_type: Optional[FirmType] = None
    crd_number: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    aum: Optional[Decimal] = None
    status: Optional[FirmStatus] = None


class FirmRead(FirmBase):
    id: uuid.UUID
    status: FirmStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
