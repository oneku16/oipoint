from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.modules.identity.infra.models import UserModel


class GuideProfileModel(Base):
    __tablename__ = "guide_profiles"

    user_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    display_name: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    country_base: Mapped[str] = mapped_column(String(2), nullable=False)
    cities: Mapped[str] = mapped_column(String(400), default="", nullable=False)
    languages: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    regions: Mapped[str] = mapped_column(String(400), default="", nullable=False)
    years_of_experience: Mapped[int | None] = mapped_column(Integer, nullable=True)
    experience_items: Mapped[str] = mapped_column(String(2000), default="", nullable=False)
    certificates: Mapped[str] = mapped_column(String(2000), default="", nullable=False)
    bio: Mapped[str] = mapped_column(String(4000), default="", nullable=False)
    contact_links: Mapped[str] = mapped_column(String(2000), default="", nullable=False)
    contact_whatsapp: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(64), default="", nullable=False)

    verification_status: Mapped[str] = mapped_column(String(16), default="unverified", nullable=False)

    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user: Mapped[UserModel] = relationship()

