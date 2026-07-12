import uuid
from typing import Optional

from sqlalchemy import Column, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlmodel import Field

from app.models.base import TimestampMixin, enum_check
from app.models.enums import AdvisorStatus


class Advisor(TimestampMixin, table=True):
    __tablename__ = "advisor"
    __table_args__ = (enum_check("advisor", "status", AdvisorStatus),)

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
    )
    firm_id: uuid.UUID = Field(
        sa_column=Column(
            PgUUID(as_uuid=True),
            ForeignKey("firm.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    practice_id: Optional[uuid.UUID] = Field(
        default=None,
        sa_column=Column(
            PgUUID(as_uuid=True),
            ForeignKey("practice.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    first_name: str = Field(sa_column=Column(String(100), nullable=False))
    last_name: str = Field(sa_column=Column(String(100), nullable=False))
    email: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    phone: Optional[str] = Field(default=None, sa_column=Column(String(50)))
    title: Optional[str] = Field(default=None, sa_column=Column(String(150)))
    crd_number: Optional[str] = Field(default=None, sa_column=Column(String(50)))
    bio: Optional[str] = Field(default=None, sa_column=Column(Text))
    status: AdvisorStatus = Field(
        default=AdvisorStatus.ACTIVE,
        sa_column=Column(
            String(20),
            nullable=False,
            server_default=AdvisorStatus.ACTIVE.value,
        ),
    )
