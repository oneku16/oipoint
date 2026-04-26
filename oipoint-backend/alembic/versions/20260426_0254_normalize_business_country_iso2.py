"""normalize_business_country_iso2

Revision ID: f2d1961350d3
Revises: 70a778fb74dc
Create Date: 2026-04-26 02:54:37.959480

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f2d1961350d3'
down_revision: Union[str, None] = '70a778fb74dc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Normalize legacy country display names to ISO-2 codes.
    # Handles mixed case + leading/trailing whitespace via lower(btrim(country)).
    op.execute(
        sa.text(
            """
            UPDATE businesses
            SET country = CASE lower(btrim(country))
              WHEN 'kyrgyzstan' THEN 'kg'
              WHEN 'kazakhstan' THEN 'kz'
              WHEN 'uzbekistan' THEN 'uz'
              WHEN 'tajikistan' THEN 'tj'
              WHEN 'turkmenistan' THEN 'tm'
              ELSE lower(btrim(country))
            END
            WHERE country IS NOT NULL
            """
        )
    )


def downgrade() -> None:
    # Best-effort reversible mapping for the five ISO-2 codes we normalize to.
    op.execute(
        sa.text(
            """
            UPDATE businesses
            SET country = CASE country
              WHEN 'kg' THEN 'Kyrgyzstan'
              WHEN 'kz' THEN 'Kazakhstan'
              WHEN 'uz' THEN 'Uzbekistan'
              WHEN 'tj' THEN 'Tajikistan'
              WHEN 'tm' THEN 'Turkmenistan'
              ELSE country
            END
            """
        )
    )
