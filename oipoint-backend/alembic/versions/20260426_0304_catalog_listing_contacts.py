"""catalog_listing_contacts

Revision ID: 3e2c456fd53f
Revises: f2d1961350d3
Create Date: 2026-04-26 03:04:38.266494

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '3e2c456fd53f'
down_revision: Union[str, None] = 'f2d1961350d3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("businesses", sa.Column("contact_phone", sa.String(length=40), nullable=True))
    op.add_column("businesses", sa.Column("contact_whatsapp", sa.String(length=40), nullable=True))
    op.add_column("businesses", sa.Column("website", sa.String(length=240), nullable=True))
    op.add_column("businesses", sa.Column("price_range", sa.String(length=60), nullable=True))


def downgrade() -> None:
    op.drop_column("businesses", "price_range")
    op.drop_column("businesses", "website")
    op.drop_column("businesses", "contact_whatsapp")
    op.drop_column("businesses", "contact_phone")
