"""media table

Revision ID: 5e44a7bcd0a1
Revises: 9a1b8c6f9d21
Create Date: 2026-04-26 06:33:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "5e44a7bcd0a1"
down_revision: Union[str, None] = "9a1b8c6f9d21"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "media",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entity_type", sa.String(length=32), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("media_type", sa.String(length=10), nullable=False),
        sa.Column("public_id", sa.String(length=255), nullable=False),
        sa.Column("secure_url", sa.Text(), nullable=False),
        sa.Column("thumbnail_url", sa.Text(), nullable=True),
        sa.Column("original_filename", sa.String(length=255), nullable=True),
        sa.Column("format", sa.String(length=20), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("duration", sa.Float(), nullable=True),
        sa.Column("bytes", sa.Integer(), nullable=False),
        sa.Column("alt_text", sa.String(length=240), nullable=True),
        sa.Column("caption", sa.String(length=1000), nullable=True),
        sa.Column("sort_order", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_media_owner_user_id", "media", ["owner_user_id"], unique=False)
    op.create_index("ix_media_entity_type", "media", ["entity_type"], unique=False)
    op.create_index("ix_media_entity_id", "media", ["entity_id"], unique=False)
    op.create_index("ix_media_public_id", "media", ["public_id"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_media_public_id", table_name="media")
    op.drop_index("ix_media_entity_id", table_name="media")
    op.drop_index("ix_media_entity_type", table_name="media")
    op.drop_index("ix_media_owner_user_id", table_name="media")
    op.drop_table("media")

