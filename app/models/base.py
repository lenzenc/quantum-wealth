from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, func
from sqlmodel import Field, SQLModel


def enum_check(table: str, col: str, enum_cls) -> CheckConstraint:
    """Build a named CHECK constraint whose members mirror an enum's values.

    Example: enum_check("firm", "status", FirmStatus) →
        CHECK (status IN ('Active', 'Inactive', 'Archived')) CONSTRAINT ck_firm_status
    """
    vals = ", ".join(f"'{e.value}'" for e in enum_cls)
    return CheckConstraint(f"{col} IN ({vals})", name=f"ck_{table}_{col}")


class TimestampMixin(SQLModel):
    created_at: datetime = Field(
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={"server_default": func.now(), "nullable": False},
        default=None,
    )
    updated_at: Optional[datetime] = Field(
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={"server_default": func.now(), "onupdate": func.now()},
        default=None,
    )
