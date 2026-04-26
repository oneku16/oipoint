"""business verified_at

Revision ID: 1d2f0f3b5c2a
Revises: 8d5b1e0b6f71
Create Date: 2026-04-26 01:10:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "1d2f0f3b5c2a"
down_revision: Union[str, None] = "8d5b1e0b6f71"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("businesses", sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("businesses", "verified_at")

