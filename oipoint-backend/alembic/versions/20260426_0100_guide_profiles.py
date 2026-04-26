"""guide profiles

Revision ID: 8d5b1e0b6f71
Revises: a3c64f77c3f0
Create Date: 2026-04-26 01:00:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "8d5b1e0b6f71"
down_revision: Union[str, None] = "a3c64f77c3f0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "guide_profiles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("country_base", sa.String(length=2), nullable=False),
        sa.Column("cities", sa.String(length=400), nullable=False, server_default=""),
        sa.Column("languages", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("bio", sa.String(length=4000), nullable=False, server_default=""),
        sa.Column("contact_links", sa.String(length=2000), nullable=False, server_default=""),
        sa.Column("verified", sa.Boolean(), nullable=False, server_default=sa.text("false")),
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
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )


def downgrade() -> None:
    op.drop_table("guide_profiles")

