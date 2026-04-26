from __future__ import annotations

from fastapi import APIRouter, File, UploadFile, status

from app.core.config import get_settings
from app.core.deps import CurrentUserDep, DBSession
from app.core.responses import envelope
from app.modules.catalog.infra.repository import CatalogRepository
from app.modules.guides.infra.repository import GuidesRepository
from app.modules.identity.infra.repository import SqlUserRepository
from app.modules.media.application.cloudinary_service import CloudinaryMediaService
from app.modules.media.infra.repository import MediaRepository

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/me/avatar", status_code=status.HTTP_201_CREATED)
def upload_avatar(db: DBSession, current: CurrentUserDep, file: UploadFile = File(...)) -> dict:
    settings = get_settings()
    media_repo = MediaRepository(db)
    svc = CloudinaryMediaService(
        settings=settings,
        media_repo=media_repo,
        catalog_repo=CatalogRepository(db),
        guides_repo=GuidesRepository(db),
        db_session=db,
    )

    # Replace previous avatar: destroy existing and remove metadata.
    old = media_repo.list_avatar_media(owner_user_id=current.id)
    for m in old:
        try:
            svc.delete(media_id=m.id, requester_user_id=current.id, is_admin=True)
        except Exception:
            # best-effort
            pass

    is_admin = current.role == "admin"
    m = svc.upload(
        owner_user_id=current.id,
        is_admin=is_admin,
        file=file,
        entity_type="user_avatar",
        entity_id=None,
        alt_text=None,
        caption=None,
        size_limit_bytes=5 * 1024 * 1024,
        allowed_media_types={"image"},
    )

    # Sync primary avatar URL onto user for compatibility.
    SqlUserRepository(db).set_avatar_url(current.id, m.secure_url)
    db.commit()
    return envelope({"ok": True, "avatar_url": m.secure_url, "media_id": str(m.id)})

