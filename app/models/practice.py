import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlmodel import Field, Relationship

from app.models.base import TimestampMixin, enum_check
from app.models.enums import PracticeStatus

if TYPE_CHECKING:
    from app.models.address import Address


class Practice(TimestampMixin, table=True):
    __tablename__ = "practice"
    __table_args__ = (enum_check("practice", "status", PracticeStatus),)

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
    name: str = Field(sa_column=Column(String(255), nullable=False))
    description: Optional[str] = Field(default=None, sa_column=Column(String(1000)))
    email: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    phone: Optional[str] = Field(default=None, sa_column=Column(String(50)))
    status: PracticeStatus = Field(
        default=PracticeStatus.ACTIVE,
        sa_column=Column(
            String(20),
            nullable=False,
            server_default=PracticeStatus.ACTIVE.value,
        ),
    )
    office_address_id: Optional[uuid.UUID] = Field(
        default=None,
        foreign_key="address.id",
        nullable=True,
        unique=True,
    )
    office_address: Optional["Address"] = Relationship(
        sa_relationship_kwargs={"lazy": "selectin"},
    )
