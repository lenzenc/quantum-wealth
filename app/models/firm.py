import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import CheckConstraint, Column, Numeric, String
from sqlmodel import Field

from app.models.base import TimestampMixin
from app.models.enums import FirmStatus, FirmType


def _enum_check(col: str, enum_cls) -> CheckConstraint:
    """Build a named CHECK constraint whose members mirror an enum's values."""
    vals = ", ".join(f"'{e.value}'" for e in enum_cls)
    return CheckConstraint(f"{col} IN ({vals})", name=f"ck_firm_{col}")


class Firm(TimestampMixin, table=True):
    __tablename__ = "firm"
    __table_args__ = (
        _enum_check("firm_type", FirmType),
        _enum_check("status", FirmStatus),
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
