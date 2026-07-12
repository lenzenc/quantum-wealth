import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, Numeric, String
from sqlmodel import Field, Relationship

from app.models.base import TimestampMixin, enum_check
from app.models.enums import FirmStatus, FirmType

if TYPE_CHECKING:
    from app.models.address import Address


class Firm(TimestampMixin, table=True):
    __tablename__ = "firm"
    __table_args__ = (
        enum_check("firm", "firm_type", FirmType),
        enum_check("firm", "status", FirmStatus),
    )

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
    )
    name: str = Field(sa_column=Column(String(255), nullable=False))
    legal_name: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    firm_type: Optional[FirmType] = Field(
        default=None,
        sa_column=Column(String(50)),
    )
    crd_number: Optional[str] = Field(default=None, sa_column=Column(String(50)))
    email: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    phone: Optional[str] = Field(default=None, sa_column=Column(String(50)))
    website: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    aum: Optional[Decimal] = Field(
        default=None,
        sa_column=Column(Numeric(19, 4)),
    )
    status: FirmStatus = Field(
        default=FirmStatus.ACTIVE,
        sa_column=Column(String(20), nullable=False, server_default=FirmStatus.ACTIVE.value),
    )
    address_id: uuid.UUID = Field(
        foreign_key="address.id",
        nullable=False,
        unique=True,
    )
    address: "Address" = Relationship(
        sa_relationship_kwargs={"lazy": "selectin"},
    )
