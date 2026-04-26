"""Media: upload/list/delete + avatar shortcut (Cloudinary mocked)."""

from __future__ import annotations

from io import BytesIO
from uuid import UUID

import pytest


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def _mock_cloudinary(monkeypatch):
    # Mock Cloudinary upload/destroy
    n = {"i": 0}

    def upload(file, folder, resource_type, unique_filename, overwrite):
        assert folder
        assert resource_type in {"image", "video"}
        n["i"] += 1
        return {
            "public_id": f"{folder}/mock_{resource_type}_{n['i']}",
            "secure_url": f"https://res.cloudinary.com/demo/{resource_type}/upload/v1/mock",
            "format": "jpg" if resource_type == "image" else "mp4",
            "width": 800,
            "height": 600,
            "duration": 3.2 if resource_type == "video" else None,
            "bytes": 1234,
        }

    def destroy(public_id, resource_type):
        return {"result": "ok"}

    monkeypatch.setenv("CLOUDINARY_CLOUD_NAME", "demo")
    monkeypatch.setenv("CLOUDINARY_API_KEY", "demo")
    monkeypatch.setenv("CLOUDINARY_API_SECRET", "demo")

    from app.core.config import get_settings
    get_settings.cache_clear()

    import cloudinary.uploader

    monkeypatch.setattr(cloudinary.uploader, "upload", upload)
    monkeypatch.setattr(cloudinary.uploader, "destroy", destroy)


def test_unauthenticated_upload_rejected(client):
    r = client.post(
        "/api/v1/media/upload",
        files={"file": ("x.jpg", b"abc", "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": str(UUID(int=0))},
    )
    assert r.status_code == 401


def test_invalid_type_rejected(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("x.exe", b"abc", "application/octet-stream")},
        data={"entity_type": "guide_profile"},
    )
    assert r.status_code == 422


def test_spoofed_jpg_rejected_signature(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("fake.jpg", b"this is not a jpeg", "image/jpeg")},
        data={"entity_type": "guide_profile"},
    )
    assert r.status_code == 400


def test_mismatched_mime_rejected(client, make_user):
    _, token = make_user()
    # looks like jpeg but wrong content_type
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("photo.jpg", b"\xFF\xD8\xFF\xE0" + b"x" * 20, "text/plain")},
        data={"entity_type": "guide_profile"},
    )
    assert r.status_code == 400


def test_valid_jpg_accepted(client, make_user):
    _, token = make_user()
    # Minimal jpeg signature bytes (SOI)
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("photo.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "guide_profile"},
    )
    # guide_profile requires guide profile to exist; so create one first
    if r.status_code == 404 and r.json().get("error", {}).get("code") == "guide_not_found":
        # create guide profile
        client.post(
            "/api/v1/guides/me",
            headers=_h(token),
            json={
                "display_name": "Aibek",
                "country_base": "kg",
                "cities": "",
                "languages": "",
                "regions": "",
                "years_of_experience": None,
                "experience_items": "",
                "certificates": "",
                "bio": "Guide bio long enough for validation in the test suite.",
                "contact_links": "",
                "contact_whatsapp": "",
                "contact_phone": "",
            },
        )
        r = client.post(
            "/api/v1/media/upload",
            headers=_h(token),
            files={"file": ("photo.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
            data={"entity_type": "guide_profile"},
        )
    assert r.status_code == 201, r.text


def test_video_avatar_rejected(client, make_user):
    _, token = make_user()
    # mp4 signature: contains ftyp
    mp4_head = b"\x00\x00\x00\x18ftypisom" + b"\x00" * 16
    r = client.post(
        "/api/v1/users/me/avatar",
        headers=_h(token),
        files={"file": ("avatar.mp4", mp4_head + b"x" * 10, "video/mp4")},
    )
    assert r.status_code == 400


def test_generic_video_accepted(client, make_user):
    _, token = make_user()
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Service media",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]
    mp4_head = b"\x00\x00\x00\x18ftypisom" + b"\x00" * 16
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("clip.mp4", mp4_head + b"x" * 10, "video/mp4")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 201, r.text


def test_extension_mime_mismatch_jpg_png_rejected(client, make_user):
    _, token = make_user()
    # jpg filename but png mime and jpeg bytes
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("photo.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/png")},
        data={"entity_type": "guide_profile"},
    )
    assert r.status_code == 400


def test_extension_mime_mismatch_png_jpg_rejected(client, make_user):
    _, token = make_user()
    png = b"\x89PNG\r\n\x1a\n" + b"x" * 20
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("photo.png", png, "image/jpeg")},
        data={"entity_type": "guide_profile"},
    )
    assert r.status_code == 400


def test_extension_mime_mismatch_mp4_webm_rejected(client, make_user):
    _, token = make_user()
    mp4_head = b"\x00\x00\x00\x18ftypisom" + b"\x00" * 16
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Service media",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("clip.mp4", mp4_head + b"x" * 10, "video/webm")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 400


def test_extension_mime_mismatch_webm_mp4_rejected(client, make_user):
    _, token = make_user()
    webm = b"\x1a\x45\xdf\xa3" + b"x" * 24
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Service media 2",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("clip.webm", webm, "video/mp4")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 400


def test_invalid_mp4_bytes_rejected(client, make_user):
    _, token = make_user()
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Service media 3",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]
    r = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("clip.mp4", b"not-an-mp4", "video/mp4")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 400


def test_avatar_oversize_rejected(client, make_user):
    _, token = make_user()
    big = b"\xFF\xD8\xFF" + (b"a" * (5 * 1024 * 1024 + 1))
    r = client.post(
        "/api/v1/users/me/avatar",
        headers=_h(token),
        files={"file": ("big.jpg", big, "image/jpeg")},
    )
    assert r.status_code == 413


def test_user_can_upload_avatar_and_replaces_previous(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/users/me/avatar",
        headers=_h(token),
        files={"file": ("a.jpg", b"\xFF\xD8\xFF" + b"a" * 20, "image/jpeg")},
    )
    assert r.status_code == 201
    first = r.json()["data"]["avatar_url"]

    r = client.post(
        "/api/v1/users/me/avatar",
        headers=_h(token),
        files={"file": ("b.jpg", b"\xFF\xD8\xFF" + b"b" * 20, "image/jpeg")},
    )
    assert r.status_code == 201
    assert r.json()["data"]["avatar_url"] == first  # mock returns same url


def test_user_can_upload_to_own_service_catalog_item_and_non_owner_forbidden(client, make_user):
    u1, t1 = make_user()
    u2, t2 = make_user()

    # Create a business owned by u1
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(t1),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Test service",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    r = client.post(
        "/api/v1/media/upload",
        headers=_h(t1),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 201, r.text

    r = client.post(
        "/api/v1/media/upload",
        headers=_h(t2),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 403


def test_logged_in_user_can_upload_media_to_place_they_do_not_own(client, make_user):
    _, t_owner = make_user()
    _, t_other = make_user()

    bid = client.post(
        "/api/v1/catalog",
        headers=_h(t_owner),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "Community place",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    r = client.post(
        "/api/v1/media/upload",
        headers=_h(t_other),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert r.status_code == 201, r.text


def test_media_list_and_delete(client, make_user):
    _, token = make_user()
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "Cafe media",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    up = client.post(
        "/api/v1/media/upload",
        headers=_h(token),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert up.status_code == 201
    media_id = up.json()["data"]["id"]

    rows = client.get("/api/v1/media?entity_type=catalog_item&entity_id=" + bid).json()["data"]
    assert any(r["id"] == media_id for r in rows)

    r = client.delete(f"/api/v1/media/{media_id}", headers=_h(token))
    assert r.status_code == 200


def test_non_owner_cannot_delete_media(client, make_user):
    _, t1 = make_user()
    _, t2 = make_user()
    bid = client.post(
        "/api/v1/catalog",
        headers=_h(t1),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Service media",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    up = client.post(
        "/api/v1/media/upload",
        headers=_h(t1),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    mid = up.json()["data"]["id"]
    r = client.delete(f"/api/v1/media/{mid}", headers=_h(t2))
    assert r.status_code == 403


def test_catalog_place_owner_can_delete_media_uploaded_by_someone_else(client, make_user):
    _, t_owner = make_user()
    _, t_uploader = make_user()

    bid = client.post(
        "/api/v1/catalog",
        headers=_h(t_owner),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "Place delete moderation",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    up = client.post(
        "/api/v1/media/upload",
        headers=_h(t_uploader),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert up.status_code == 201
    mid = up.json()["data"]["id"]

    r = client.delete(f"/api/v1/media/{mid}", headers=_h(t_owner))
    assert r.status_code == 200


def test_admin_can_delete_any_media(client, make_user):
    _, t_user = make_user()
    _, t_admin = make_user(role="admin")

    bid = client.post(
        "/api/v1/catalog",
        headers=_h(t_user),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "Admin delete",
            "description": "Description long enough to satisfy validators for create business.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    up = client.post(
        "/api/v1/media/upload",
        headers=_h(t_user),
        files={"file": ("x.jpg", b"\xFF\xD8\xFF" + b"x" * 20, "image/jpeg")},
        data={"entity_type": "catalog_item", "entity_id": bid},
    )
    assert up.status_code == 201
    mid = up.json()["data"]["id"]

    r = client.delete(f"/api/v1/media/{mid}", headers=_h(t_admin))
    assert r.status_code == 200


