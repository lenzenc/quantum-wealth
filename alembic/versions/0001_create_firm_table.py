"""create firm table

Revision ID: 0001
Revises:
Create Date: 2026-07-12

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "firm",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("legal_name", sa.String(255), nullable=True),
        sa.Column("firm_type", sa.String(50), nullable=True),
        sa.Column("crd_number", sa.String(50), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column("website", sa.String(255), nullable=True),
        sa.Column("aum", sa.Numeric(19, 4), nullable=True),
        sa.Column(
            "status",
            sa.String(20),
            server_default="Active",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "firm_type IN ('RIA', 'Broker-Dealer', 'Hybrid', 'Bank', 'Insurance', 'Family Office', 'Other')",
            name="ck_firm_firm_type",
        ),
        sa.CheckConstraint(
            "status IN ('Active', 'Inactive', 'Archived')",
            name="ck_firm_status",
        ),
    )


def downgrade() -> None:
    op.drop_table("firm")
