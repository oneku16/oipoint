"""extend guide profiles fields

Revision ID: 3c2c9a8e2b11
Revises: 20260426_0221_catalog_kind_places_services
Create Date: 2026-04-26 04:55:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "3c2c9a8e2b11"
down_revision: Union[str, None] = "3e2c456fd53f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "guide_profiles",
        sa.Column("display_name", sa.String(length=200), nullable=False, server_default=""),
    )
    op.add_column(
        "guide_profiles",
        sa.Column("regions", sa.String(length=400), nullable=False, server_default=""),
    )
    op.add_column(
        "guide_profiles",
        sa.Column("years_of_experience", sa.Integer(), nullable=True),
    )
    op.add_column(
        "guide_profiles",
        sa.Column("experience_items", sa.String(length=2000), nullable=False, server_default=""),
    )
    op.add_column(
        "guide_profiles",
        sa.Column("certificates", sa.String(length=2000), nullable=False, server_default=""),
    )
    op.add_column(
        "guide_profiles",
        sa.Column("contact_whatsapp", sa.String(length=64), nullable=False, server_default=""),
    )
    op.add_column(
        "guide_profiles",
        sa.Column("contact_phone", sa.String(length=64), nullable=False, server_default=""),
    )
    op.add_column(
        "guide_profiles",
        sa.Column(
            "verification_status",
            sa.String(length=16),
            nullable=False,
            server_default="unverified",
        ),
    )


def downgrade() -> None:
    op.drop_column("guide_profiles", "verification_status")
    op.drop_column("guide_profiles", "contact_phone")
    op.drop_column("guide_profiles", "contact_whatsapp")
    op.drop_column("guide_profiles", "certificates")
    op.drop_column("guide_profiles", "experience_items")
    op.drop_column("guide_profiles", "years_of_experience")
    op.drop_column("guide_profiles", "regions")
    op.drop_column("guide_profiles", "display_name")

