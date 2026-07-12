import uuid
from typing import Optional

from sqlalchemy import CheckConstraint, Column, String
from sqlmodel import Field

from app.models.base import TimestampMixin, enum_check
from app.models.enums import USState


class Address(TimestampMixin, table=True):
    __tablename__ = "address"
    __table_args__ = (
        enum_check("address", "state", USState),
        CheckConstraint("country = 'US'", name="ck_address_country"),
    )

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
    )
    line1: str = Field(sa_column=Column(String(255), nullable=False))
    line2: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    city: str = Field(sa_column=Column(String(120), nullable=False))
    state: USState = Field(sa_column=Column(String(2), nullable=False))
    postal_code: str = Field(sa_column=Column(String(10), nullable=False))
    country: str = Field(
        default="US",
        sa_column=Column(String(2), nullable=False, server_default="US"),
    )
