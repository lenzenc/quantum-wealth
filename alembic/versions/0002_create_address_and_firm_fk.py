"""create address table and add address_id FK to firm

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-12

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_US_STATES = (
    "'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'DC', 'FL', "
    "'GA', 'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', "
    "'MD', 'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', "
    "'NJ', 'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', "
    "'SC', 'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'"
)


def upgrade() -> None:
    op.create_table(
        "address",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("line1", sa.String(255), nullable=False),
        sa.Column("line2", sa.String(255), nullable=True),
        sa.Column("city", sa.String(120), nullable=False),
        sa.Column("state", sa.String(2), nullable=False),
        sa.Column("postal_code", sa.String(10), nullable=False),
        sa.Column(
            "country",
            sa.String(2),
            server_default="US",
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
            f"state IN ({_US_STATES})",
            name="ck_address_state",
        ),
        sa.CheckConstraint(
            "country = 'US'",
            name="ck_address_country",
        ),
    )

    op.add_column("firm", sa.Column("address_id", sa.UUID(), nullable=False))
    op.create_unique_constraint("uq_firm_address_id", "firm", ["address_id"])
    op.create_foreign_key(
        "fk_firm_address_id",
        "firm",
        "address",
        ["address_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_firm_address_id", "firm", type_="foreignkey")
    op.drop_constraint("uq_firm_address_id", "firm", type_="unique")
    op.drop_column("firm", "address_id")
    op.drop_table("address")
