"""catalog_kind_places_services

Revision ID: 70a778fb74dc
Revises: 1d2f0f3b5c2a
Create Date: 2026-04-26 02:21:27.938027

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '70a778fb74dc'
down_revision: Union[str, None] = '1d2f0f3b5c2a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("businesses", sa.Column("catalog_kind", sa.String(length=10), nullable=True))
    op.add_column("businesses", sa.Column("address", sa.String(length=240), nullable=True))
    op.add_column("businesses", sa.Column("latitude", sa.Float(), nullable=True))
    op.add_column("businesses", sa.Column("longitude", sa.Float(), nullable=True))

    # Backfill catalog_kind + remap legacy types into the new taxonomy.
    # Existing rows are inferred (per product decision).
    op.execute(
        sa.text(
            """
            UPDATE businesses
            SET
              catalog_kind = CASE
                WHEN type = 'cafe' THEN 'place'
                WHEN type IN ('guide', 'hotel', 'rental') THEN 'service'
                ELSE 'service'
              END,
              type = CASE
                WHEN type = 'guide' THEN 'tour_guide'
                WHEN type = 'hotel' THEN 'accommodation'
                WHEN type = 'rental' THEN 'car_rental'
                ELSE type
              END
            WHERE catalog_kind IS NULL
            """
        )
    )

    # Safety net: ensure no NULLs remain (future-proof if rows existed with NULL type).
    op.execute(sa.text("UPDATE businesses SET catalog_kind = 'service' WHERE catalog_kind IS NULL"))

    op.alter_column("businesses", "catalog_kind", existing_type=sa.String(length=10), nullable=False)
    op.create_index("ix_businesses_catalog_kind", "businesses", ["catalog_kind"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_businesses_catalog_kind", table_name="businesses")

    # Best-effort revert of remapped legacy types.
    op.execute(
        sa.text(
            """
            UPDATE businesses
            SET type = CASE
              WHEN type = 'tour_guide' THEN 'guide'
              WHEN type = 'accommodation' THEN 'hotel'
              WHEN type = 'car_rental' THEN 'rental'
              ELSE type
            END
            """
        )
    )

    op.drop_column("businesses", "longitude")
    op.drop_column("businesses", "latitude")
    op.drop_column("businesses", "address")
    op.drop_column("businesses", "catalog_kind")
