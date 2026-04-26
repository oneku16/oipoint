from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, File, Form, UploadFile, status

from app.core.config import get_settings
from app.core.deps import CurrentUserDep, DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.catalog.infra.repository import CatalogRepository
from app.modules.guides.infra.repository import GuidesRepository
from app.modules.media.api.schemas import EntityType, MediaOut, MediaUploadResponseOut
from app.modules.media.application.cloudinary_service import CloudinaryMediaService
from app.modules.media.infra.repository import MediaRepository

router = APIRouter(prefix="/media", tags=["media"])


def _out(m) -> MediaOut:
    return MediaOut(
        id=m.id,
        owner_user_id=m.owner_user_id,
        entity_type=m.entity_type,  # type: ignore[arg-type]
        entity_id=m.entity_id,
        media_type=m.media_type,  # type: ignore[arg-type]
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


@router.post("/upload", status_code=status.HTTP_201_CREATED)
def upload(
    db: DBSession,
    current: CurrentUserDep,
    file: UploadFile = File(...),
    entity_type: EntityType = Form(...),
    entity_id: UUID | None = Form(default=None),
    alt_text: str | None = Form(default=None),
    caption: str | None = Form(default=None),
) -> dict:
    settings = get_settings()
    media_repo = MediaRepository(db)
    svc = CloudinaryMediaService(
        settings=settings,
        media_repo=media_repo,
        catalog_repo=CatalogRepository(db),
        guides_repo=GuidesRepository(db),
        db_session=db,
    )

    max_bytes = 10 * 1024 * 1024
    if entity_type == "user_avatar":
        max_bytes = 5 * 1024 * 1024
    # videos get larger cap
    if file.filename and file.filename.lower().endswith((".mp4", ".mov", ".webm")):
        max_bytes = 100 * 1024 * 1024

    is_admin = current.role == "admin"
    m = svc.upload(
        owner_user_id=current.id,
        is_admin=is_admin,
        file=file,
        entity_type=entity_type,
        entity_id=entity_id,
        alt_text=alt_text,
        caption=caption,
        size_limit_bytes=max_bytes,
    )
    db.commit()
    return envelope(
        MediaUploadResponseOut(
            id=m.id,
            media_type=m.media_type,  # type: ignore[arg-type]
            secure_url=m.secure_url,
            thumbnail_url=m.thumbnail_url,
            public_id=m.public_id,
            entity_type=m.entity_type,  # type: ignore[arg-type]
            entity_id=m.entity_id,
        ).model_dump()
    )


@router.get("")
def list_media(
    db: DBSession,
    entity_type: EntityType,
    entity_id: UUID,
) -> dict:
    items = MediaRepository(db).list_for_entity(entity_type=entity_type, entity_id=entity_id)
    return envelope([_out(i).model_dump() for i in items])


@router.delete("/{media_id}")
def delete_media(db: DBSession, current: CurrentUserDep, media_id: UUID) -> dict:
    settings = get_settings()
    svc = CloudinaryMediaService(
        settings=settings,
        media_repo=MediaRepository(db),
        catalog_repo=CatalogRepository(db),
        guides_repo=GuidesRepository(db),
        db_session=db,
    )
    is_admin = current.role == "admin"
    svc.delete(media_id=media_id, requester_user_id=current.id, is_admin=is_admin)
    db.commit()
    return envelope({"ok": True})

