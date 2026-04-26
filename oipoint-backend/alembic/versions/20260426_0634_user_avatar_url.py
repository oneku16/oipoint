"""user avatar_url

Revision ID: 91d4a6c7b2f0
Revises: 5e44a7bcd0a1
Create Date: 2026-04-26 06:34:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "91d4a6c7b2f0"
down_revision: Union[str, None] = "5e44a7bcd0a1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("avatar_url", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "avatar_url")

