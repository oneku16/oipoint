"""Catalog: business creation, review posting, ratings aggregation."""

from __future__ import annotations


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


def _create_business(client, token: str) -> str:
    r = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Pamir Discovery Tours",
            "description": "Local guiding service for the Pamir Highway with multi-day options.",
            "country": "tj",
            "city": "Khorog",
        },
    )
    assert r.status_code == 201, r.text
    return r.json()["data"]["id"]


def test_create_and_list_business(client, make_user):
    _, owner_token = make_user()
    bid = _create_business(client, owner_token)
    r = client.get("/api/v1/catalog?country=tj")
    assert r.status_code == 200
    rows = r.json()["data"]
    assert any(row["id"] == bid for row in rows)


def test_catalog_country_filter_normalization(client, make_user):
    _, token = make_user()
    kg_id = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "KG Cafe",
            "description": "Coffee place in Bishkek to validate country filtering behavior.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]
    kz_id = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "KZ Cafe",
            "description": "Coffee place in Almaty to validate country filtering behavior.",
            "country": "kz",
            "city": "Almaty",
        },
    ).json()["data"]["id"]

    all_rows = client.get("/api/v1/catalog?catalog_kind=place").json()["data"]
    all_ids = {row["id"] for row in all_rows}
    assert kg_id in all_ids
    assert kz_id in all_ids

    rows = client.get("/api/v1/catalog?catalog_kind=place&country=kyrgyzstan").json()["data"]
    ids = {row["id"] for row in rows}
    assert kg_id in ids
    assert kz_id not in ids

    rows = client.get("/api/v1/catalog?catalog_kind=place&country=Kyrgyzstan").json()["data"]
    ids = {row["id"] for row in rows}
    assert kg_id in ids
    assert kz_id not in ids

    rows = client.get("/api/v1/catalog?catalog_kind=place&country=all").json()["data"]
    ids = {row["id"] for row in rows}
    assert kg_id in ids
    assert kz_id in ids


def test_catalog_country_filter_finds_legacy_persisted_rows(client, make_user):
    # Simulate a pre-migration DB that had display names in businesses.country.
    from uuid import uuid4

    from app.core.db import SessionLocal
    from app.modules.catalog.infra.models import BusinessModel
    from sqlalchemy import text

    legacy_id = uuid4()
    with SessionLocal() as session:
        session.add(
            BusinessModel(
                id=legacy_id,
                catalog_kind="place",
                type="cafe",
                name="Legacy Country Cafe",
                description="Inserted directly to simulate old persisted country formats.",
                country=" Kyrgyzstan ",
                city="Bishkek",
                verified=False,
                created_by=None,
            )
        )
        session.commit()
        # Apply the same normalization the Alembic backfill does.
        session.execute(
            text(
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
                WHERE id = :bid
                """
            ),
            {"bid": legacy_id},
        )
        session.commit()

    rows = client.get("/api/v1/catalog?catalog_kind=place&country=kyrgyzstan").json()["data"]
    assert any(r["id"] == str(legacy_id) for r in rows)

    rows = client.get("/api/v1/catalog?catalog_kind=place&country=kg").json()["data"]
    assert any(r["id"] == str(legacy_id) for r in rows)

    rows = client.get("/api/v1/catalog?catalog_kind=place&country=all").json()["data"]
    assert any(r["id"] == str(legacy_id) for r in rows)


def test_post_review_requires_auth(client, make_user):
    _, owner_token = make_user()
    bid = _create_business(client, owner_token)
    r = client.post(
        f"/api/v1/catalog/{bid}/reviews", json={"rating": 5, "content": "Great experience overall."}
    )
    assert r.status_code == 401


def test_create_business_requires_auth(client):
    r = client.post(
        "/api/v1/catalog",
        json={
            "catalog_kind": "service",
            "type": "tour",
            "name": "Unauthed create",
            "description": "This should be rejected because the user is not authenticated.",
            "country": "kg",
            "city": "Bishkek",
        },
    )
    assert r.status_code == 401


def test_create_business_requires_catalog_kind(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "type": "cafe",
            "name": "Missing kind",
            "description": "Description long enough to satisfy validators for business create.",
            "country": "kg",
            "city": "Bishkek",
        },
    )
    assert r.status_code == 422


def test_create_business_rejects_non_iso_country(client, make_user):
    _, owner_token = make_user()
    r = client.post(
        "/api/v1/catalog",
        headers=_h(owner_token),
        json={
            "catalog_kind": "service",
            "type": "accommodation",
            "name": "Country validation hotel",
            "description": "Description long enough to satisfy validators for business create.",
            "country": "Tajikistan",
            "city": "Dushanbe",
        },
    )
    assert r.status_code == 422


def test_review_aggregates_average(client, make_user):
    _, owner_token = make_user()
    _, reviewer1 = make_user()
    _, reviewer2 = make_user()

    bid = _create_business(client, owner_token)

    r = client.post(
        f"/api/v1/catalog/{bid}/reviews",
        headers=_h(reviewer1),
        json={"rating": 4, "content": "Solid trip with knowledgeable guides."},
    )
    assert r.status_code == 201
    r = client.post(
        f"/api/v1/catalog/{bid}/reviews",
        headers=_h(reviewer2),
        json={"rating": 5, "content": "Outstanding service from start to finish."},
    )
    assert r.status_code == 201

    detail = client.get(f"/api/v1/catalog/{bid}").json()["data"]
    assert detail["business"]["rating_count"] == 2
    assert detail["business"]["rating_avg"] == 4.5


def test_review_one_per_user(client, make_user):
    _, owner_token = make_user()
    _, reviewer = make_user()
    bid = _create_business(client, owner_token)
    body = {"rating": 4, "content": "Pretty good service overall."}
    assert (
        client.post(f"/api/v1/catalog/{bid}/reviews", headers=_h(reviewer), json=body).status_code
        == 201
    )
    r = client.post(f"/api/v1/catalog/{bid}/reviews", headers=_h(reviewer), json=body)
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "review_exists"


def test_owner_can_update_business_and_non_owner_forbidden(client, make_user):
    _, owner_token = make_user()
    _, other_token = make_user()
    bid = _create_business(client, owner_token)

    r = client.patch(
        f"/api/v1/catalog/{bid}",
        headers=_h(other_token),
        json={"description": "This should be rejected because the user isn't the owner."},
    )
    assert r.status_code == 403

    r = client.patch(
        f"/api/v1/catalog/{bid}",
        headers=_h(owner_token),
        json={"description": "Updated description long enough to satisfy validation rules."},
    )
    assert r.status_code == 200
    assert "Updated description" in r.json()["data"]["description"]


def test_catalog_mine_lists_owned(client, make_user):
    _, owner_token = make_user()
    _, other_token = make_user()

    owned_id = _create_business(client, owner_token)
    _create_business(client, other_token)

    r = client.get("/api/v1/catalog/mine", headers=_h(owner_token))
    assert r.status_code == 200
    rows = r.json()["data"]
    assert any(b["id"] == owned_id for b in rows)
    assert all(b["created_by"] is not None for b in rows)


def test_catalog_kind_and_type_filtering(client, make_user):
    _, token = make_user()

    place_id = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "Test Cafe",
            "description": "A place to test type filtering with good coffee and seats.",
            "country": "kg",
            "city": "Bishkek",
        },
    ).json()["data"]["id"]

    service_id = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Test Guide",
            "description": "A service listing to test kind filtering and tour guide type.",
            "country": "kg",
            "city": "Karakol",
        },
    ).json()["data"]["id"]

    r = client.get("/api/v1/catalog?catalog_kind=place&type=cafe")
    assert r.status_code == 200
    rows = r.json()["data"]
    ids = {row["id"] for row in rows}
    assert place_id in ids
    assert service_id not in ids

    r = client.get("/api/v1/catalog?catalog_kind=service&type=tour_guide")
    assert r.status_code == 200
    rows = r.json()["data"]
    ids = {row["id"] for row in rows}
    assert service_id in ids
    assert place_id not in ids


def test_create_business_rejects_invalid_type_for_kind(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "place",
            "type": "tour_guide",
            "name": "Bad combo",
            "description": "Description long enough to satisfy validators for create.",
            "country": "kg",
            "city": "Bishkek",
        },
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "invalid_type_for_kind"


def test_create_business_rejects_service_with_place_only_type(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "natural_location",
            "name": "Bad service combo",
            "description": "Description long enough to satisfy validators for create.",
            "country": "kg",
            "city": "Bishkek",
        },
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "invalid_type_for_kind"


def test_create_business_unverified_by_default(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "place",
            "type": "cafe",
            "name": "Unverified cafe",
            "description": "Description long enough to satisfy validators for business create.",
            "country": "kg",
            "city": "Bishkek",
        },
    )
    assert r.status_code == 201
    assert r.json()["data"]["verified"] is False


def test_invalid_catalog_kind_validation(client, make_user):
    _, token = make_user()
    r = client.get("/api/v1/catalog?catalog_kind=invalid")
    assert r.status_code == 422

    r = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "invalid",
            "type": "cafe",
            "name": "Bad kind",
            "description": "Description long enough to satisfy validators for create.",
            "country": "kg",
            "city": "Bishkek",
        },
    )
    assert r.status_code == 422
