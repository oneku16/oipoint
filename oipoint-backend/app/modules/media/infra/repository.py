from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.media.domain.entities import Media
from app.modules.media.infra.models import MediaModel


def _to_media(m: MediaModel) -> Media:
    return Media(
        id=m.id,
        owner_user_id=m.owner_user_id,
        entity_type=m.entity_type,
        entity_id=m.entity_id,
        media_type=m.media_type,
        public_id=m.public_id,
        secure_url=m.secure_url,
        thumbnail_url=m.thumbnail_url,
        original_filename=m.original_filename,
        format=m.format,
        width=m.width,
        height=m.height,
        duration=m.duration,
        bytes=m.bytes,
        alt_text=m.alt_text,
        caption=m.caption,
        sort_order=m.sort_order,
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


class MediaRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def add(self, media: Media) -> Media:
        m = MediaModel(
            id=media.id,
            owner_user_id=media.owner_user_id,
            entity_type=media.entity_type,
            entity_id=media.entity_id,
            media_type=media.media_type,
            public_id=media.public_id,
            secure_url=media.secure_url,
            thumbnail_url=media.thumbnail_url,
            original_filename=media.original_filename,
            format=media.format,
            width=media.width,
            height=media.height,
            duration=media.duration,
            bytes=media.bytes,
            alt_text=media.alt_text,
            caption=media.caption,
            sort_order=media.sort_order,
        )
        self.s.add(m)
        self.s.flush()
        return _to_media(m)

    def list_for_entity(self, *, entity_type: str, entity_id: UUID) -> list[Media]:
        rows = self.s.scalars(
            select(MediaModel)
            .where(MediaModel.entity_type == entity_type, MediaModel.entity_id == entity_id)
            .order_by(MediaModel.sort_order.asc(), MediaModel.created_at.asc())
        ).all()
        return [_to_media(r) for r in rows]

    def get(self, media_id: UUID) -> Media | None:
        m = self.s.get(MediaModel, media_id)
        return _to_media(m) if m else None

    def delete(self, media_id: UUID) -> bool:
        m = self.s.get(MediaModel, media_id)
        if not m:
            return False
        self.s.delete(m)
        return True

    def list_avatar_media(self, *, owner_user_id: UUID) -> list[Media]:
        rows = self.s.scalars(
            select(MediaModel).where(
                MediaModel.owner_user_id == owner_user_id, MediaModel.entity_type == "user_avatar"
            )
        ).all()
        return [_to_media(r) for r in rows]

    def touch_updated_at(self, media_id: UUID) -> None:
        m = self.s.get(MediaModel, media_id)
        if m:
            m.updated_at = datetime.now(UTC)

