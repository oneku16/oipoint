from __future__ import annotations

import re
from datetime import UTC, datetime
from uuid import UUID, uuid4

import cloudinary
import cloudinary.utils
import cloudinary.uploader
from fastapi import UploadFile

from app.core.config import Settings
from app.core.errors import APIError
from app.modules.catalog.infra.repository import CatalogRepository
from app.modules.forum.infra.models import AnswerModel, ThreadModel
from app.modules.guides.infra.repository import GuidesRepository
from app.modules.media.domain.entities import Media
from app.modules.media.infra.repository import MediaRepository
from app.modules.catalog.infra.models import BusinessModel, ReviewModel


ALLOWED_ENTITY_TYPES = {
    "user_avatar",
    "guide_profile",
    "catalog_item",
    "forum_thread",
    "forum_answer",
    "review",
}

def _sig_jpeg(head: bytes) -> bool:
    return _looks_like_jpeg(head)


def _sig_png(head: bytes) -> bool:
    return _looks_like_png(head)


def _sig_webp(head: bytes) -> bool:
    return _looks_like_webp(head)


def _sig_mp4(head: bytes) -> bool:
    return _looks_like_mp4_or_mov(head)


def _sig_webm(head: bytes) -> bool:
    return _looks_like_webm(head)


ALLOWED_MEDIA_RULES: dict[str, dict] = {
    "jpg": {"media_type": "image", "resource_type": "image", "mime_types": {"image/jpeg"}, "sig": _sig_jpeg},
    "jpeg": {"media_type": "image", "resource_type": "image", "mime_types": {"image/jpeg"}, "sig": _sig_jpeg},
    "png": {"media_type": "image", "resource_type": "image", "mime_types": {"image/png"}, "sig": _sig_png},
    "webp": {"media_type": "image", "resource_type": "image", "mime_types": {"image/webp"}, "sig": _sig_webp},
    "mp4": {"media_type": "video", "resource_type": "video", "mime_types": {"video/mp4"}, "sig": _sig_mp4},
    "mov": {"media_type": "video", "resource_type": "video", "mime_types": {"video/quicktime"}, "sig": _sig_mp4},
    "webm": {"media_type": "video", "resource_type": "video", "mime_types": {"video/webm"}, "sig": _sig_webm},
}


def _safe_filename(name: str | None) -> str | None:
    if not name:
        return None
    name = name.strip()
    name = re.sub(r"[^\w.\- ]+", "", name)
    return name[:255] if name else None


def _file_size_bytes(file: UploadFile) -> int:
    try:
        f = file.file
        pos = f.tell()
        f.seek(0, 2)
        size = int(f.tell())
        f.seek(pos)
        return size
    except Exception:
        return 0


def _read_head(file: UploadFile, n: int = 32) -> bytes:
    try:
        f = file.file
        pos = f.tell()
        f.seek(0)
        head = f.read(n)
        f.seek(0)
        # restore original position if it wasn't 0
        if pos:
            f.seek(pos)
        return head or b""
    except Exception:
        return b""


def _looks_like_jpeg(head: bytes) -> bool:
    return len(head) >= 3 and head[0:3] == b"\xFF\xD8\xFF"


def _looks_like_png(head: bytes) -> bool:
    return head.startswith(b"\x89PNG\r\n\x1a\n")


def _looks_like_webp(head: bytes) -> bool:
    # RIFF....WEBP
    return len(head) >= 12 and head[0:4] == b"RIFF" and head[8:12] == b"WEBP"


def _looks_like_webm(head: bytes) -> bool:
    return head.startswith(b"\x1a\x45\xdf\xa3")


def _looks_like_mp4_or_mov(head: bytes) -> bool:
    # Look for 'ftyp' box in first 32 bytes
    return b"ftyp" in head[:32]


class CloudinaryMediaService:
    def __init__(
        self,
        *,
        settings: Settings,
        media_repo: MediaRepository,
        catalog_repo: CatalogRepository,
        guides_repo: GuidesRepository,
        db_session,
    ) -> None:
        self.settings = settings
        self.media_repo = media_repo
        self.catalog_repo = catalog_repo
        self.guides_repo = guides_repo
        self.db = db_session

        if settings.cloudinary_cloud_name and settings.cloudinary_api_key and settings.cloudinary_api_secret:
            cloudinary.config(
                cloud_name=settings.cloudinary_cloud_name,
                api_key=settings.cloudinary_api_key,
                api_secret=settings.cloudinary_api_secret,
                secure=True,
            )

    def _require_configured(self) -> None:
        if not (
            self.settings.cloudinary_cloud_name
            and self.settings.cloudinary_api_key
            and self.settings.cloudinary_api_secret
        ):
            raise APIError("media_not_configured", "Cloudinary is not configured", 500)

    def _assert_can_attach(
        self,
        *,
        owner_user_id: UUID,
        entity_type: str,
        entity_id: UUID | None,
        is_admin: bool,
    ) -> UUID | None:
        if entity_type not in ALLOWED_ENTITY_TYPES:
            raise APIError("invalid_entity_type", "Unsupported entity_type", 422)

        if entity_type == "user_avatar":
            return None

        if entity_type == "guide_profile":
            # One guide profile per user; tie to current user.
            if not self.guides_repo.get_profile(owner_user_id):
                raise APIError("guide_not_found", "Guide profile not found", 404)
            return owner_user_id

        if not entity_id:
            raise APIError("entity_id_required", "entity_id is required for this entity_type", 422)

        if entity_type == "catalog_item":
            b = self.db.get(BusinessModel, entity_id)
            if not b:
                raise APIError("business_not_found", "Business not found", 404)
            if b.catalog_kind == "place":
                # Community places: any authenticated user can contribute media.
                return entity_id
            if not is_admin and b.created_by != owner_user_id:
                raise APIError("forbidden", "Not allowed to attach media to this catalog item", 403)
            return entity_id

        if entity_type == "forum_thread":
            t = self.db.get(ThreadModel, entity_id)
            if not t:
                raise APIError("thread_not_found", "Thread not found", 404)
            if not is_admin and t.author_id != owner_user_id:
                raise APIError("forbidden", "Not allowed to attach media to this thread", 403)
            return entity_id

        if entity_type == "forum_answer":
            a = self.db.get(AnswerModel, entity_id)
            if not a:
                raise APIError("answer_not_found", "Answer not found", 404)
            if not is_admin and a.author_id != owner_user_id:
                raise APIError("forbidden", "Not allowed to attach media to this answer", 403)
            return entity_id

        if entity_type == "review":
            r = self.db.get(ReviewModel, entity_id)
            if not r:
                raise APIError("review_not_found", "Review not found", 404)
            if not is_admin and r.user_id != owner_user_id:
                raise APIError("forbidden", "Not allowed to attach media to this review", 403)
            return entity_id

        return entity_id

    def _folder(self, *, owner_user_id: UUID, entity_type: str, entity_id: UUID | None) -> str:
        base = (self.settings.cloudinary_upload_folder or "oipoint").strip().strip("/")
        if entity_type == "user_avatar":
            return f"{base}/users/{owner_user_id}/avatar"
        if entity_type == "guide_profile":
            return f"{base}/guides/{owner_user_id}"
        if entity_type == "catalog_item" and entity_id:
            return f"{base}/catalog/{entity_id}"
        if entity_type == "forum_thread" and entity_id:
            return f"{base}/forum/threads/{entity_id}"
        if entity_type == "forum_answer" and entity_id:
            return f"{base}/forum/answers/{entity_id}"
        if entity_type == "review" and entity_id:
            return f"{base}/reviews/{entity_id}"
        return f"{base}/misc/{owner_user_id}"

    def upload(
        self,
        *,
        owner_user_id: UUID,
        is_admin: bool,
        file: UploadFile,
        entity_type: str,
        entity_id: UUID | None,
        alt_text: str | None,
        caption: str | None,
        size_limit_bytes: int,
        allowed_media_types: set[str] | None = None,
    ) -> Media:
        filename = _safe_filename(file.filename)
        ext = (filename.rsplit(".", 1)[-1].lower() if filename and "." in filename else "").lower()
        content_type = (file.content_type or "").strip().lower()
        head = _read_head(file, 32)

        rule = ALLOWED_MEDIA_RULES.get(ext)
        if not rule:
            raise APIError("invalid_media_type", "Unsupported file type", 422)
        media_type = rule["media_type"]
        resource_type = rule["resource_type"]
        if content_type not in rule["mime_types"]:
            raise APIError("invalid_mime_type", "Invalid content_type for file extension", 400)
        if not rule["sig"](head):
            raise APIError("invalid_file_signature", "Invalid file signature", 400)

        if allowed_media_types is not None and media_type not in allowed_media_types:
            raise APIError("invalid_media_type", "This media type is not allowed here", 400)

        size = _file_size_bytes(file)
        if size_limit_bytes and size and size > size_limit_bytes:
            raise APIError("file_too_large", "File is too large", 413)

        self._require_configured()

        entity_id = self._assert_can_attach(
            owner_user_id=owner_user_id, entity_type=entity_type, entity_id=entity_id, is_admin=is_admin
        )

        folder = self._folder(owner_user_id=owner_user_id, entity_type=entity_type, entity_id=entity_id)

        # Explicitly reset stream before uploading.
        try:
            file.file.seek(0)
        except Exception:
            pass

        result = cloudinary.uploader.upload(
            file.file,
            folder=folder,
            resource_type=resource_type,
            unique_filename=True,
            overwrite=False,
        )

        public_id = str(result.get("public_id") or "")
        secure_url = str(result.get("secure_url") or "")
        fmt = str(result.get("format") or ext or "bin")
        width = result.get("width")
        height = result.get("height")
        duration = result.get("duration")
        bytes_n = int(result.get("bytes") or size or 0)

        thumbnail_url = None
        if public_id and media_type == "image":
            thumb, _ = cloudinary.utils.cloudinary_url(
                public_id,
                secure=True,
                resource_type="image",
                transformation=[{"width": 600, "height": 600, "crop": "limit", "quality": "auto", "fetch_format": "auto"}],
            )
            thumbnail_url = thumb
        elif public_id and media_type == "video":
            thumb, _ = cloudinary.utils.cloudinary_url(
                public_id,
                secure=True,
                resource_type="video",
                transformation=[{"width": 600, "height": 600, "crop": "limit", "quality": "auto", "fetch_format": "jpg"}],
            )
            thumbnail_url = thumb

        m = Media(
            id=uuid4(),
            owner_user_id=owner_user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            media_type=media_type,
            public_id=public_id,
            secure_url=secure_url,
            thumbnail_url=thumbnail_url,
            original_filename=filename,
            format=fmt,
            width=int(width) if width is not None else None,
            height=int(height) if height is not None else None,
            duration=float(duration) if duration is not None else None,
            bytes=bytes_n,
            alt_text=alt_text.strip()[:240] if alt_text else None,
            caption=caption.strip()[:1000] if caption else None,
            sort_order=0,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
        )
        return self.media_repo.add(m)

    def delete(self, *, media_id: UUID, requester_user_id: UUID, is_admin: bool) -> bool:
        self._require_configured()
        m = self.media_repo.get(media_id)
        if not m:
            raise APIError("media_not_found", "Media not found", 404)
        if not is_admin and m.owner_user_id != requester_user_id:
            # Allow catalog listing owner to moderate media on their own listing.
            if m.entity_type == "catalog_item" and m.entity_id is not None:
                b = self.db.get(BusinessModel, m.entity_id)
                if b and b.created_by == requester_user_id:
                    pass
                else:
                    raise APIError("forbidden", "Not allowed to delete this media", 403)
            else:
                raise APIError("forbidden", "Not allowed to delete this media", 403)

        cloudinary.uploader.destroy(m.public_id, resource_type=("video" if m.media_type == "video" else "image"))
        self.media_repo.delete(media_id)
        return True

