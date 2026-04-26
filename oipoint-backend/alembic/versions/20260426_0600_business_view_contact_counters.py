"""business view/contact counters

Revision ID: 9a1b8c6f9d21
Revises: 3c2c9a8e2b11
Create Date: 2026-04-26 06:00:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9a1b8c6f9d21"
down_revision: Union[str, None] = "3c2c9a8e2b11"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("businesses", sa.Column("views_count", sa.Integer(), nullable=False, server_default="0"))
    op.add_column(
        "businesses", sa.Column("contact_clicks_count", sa.Integer(), nullable=False, server_default="0")
    )


def downgrade() -> None:
    op.drop_column("businesses", "contact_clicks_count")
    op.drop_column("businesses", "views_count")

