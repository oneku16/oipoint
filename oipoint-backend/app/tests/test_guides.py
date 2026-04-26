"""Guides: user-owned guide profiles and admin verification."""

from __future__ import annotations


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


def _payload(**overrides):
    base = {
        "display_name": "Aibek",
        "country_base": "kg",
        "cities": "Bishkek, Cholpon-Ata",
        "languages": "ru, en",
        "regions": "Issyk-Kul, Naryn",
        "years_of_experience": 5,
        "experience_items": "Trekking logistics; transport planning; cultural tours",
        "certificates": "First aid; mountain safety",
        "bio": "Local guide focused on Issyk-Kul trips and transport logistics.",
        "contact_links": "https://t.me/example",
        "contact_whatsapp": "+996700000000",
        "contact_phone": "+996700000000",
    }
    base.update(overrides)
    return base


def test_user_can_create_and_update_guide_profile(client, make_user):
    user, token = make_user()

    r = client.post(
        "/api/v1/guides/me",
        headers=_h(token),
        json=_payload(),
    )
    assert r.status_code == 201, r.text
    data = r.json()["data"]
    assert data["user_id"] == user["id"]
    assert data["country_base"] == "kg"
    assert data["verification_status"] == "unverified"
    assert data["verified"] is False

    r = client.patch(
        "/api/v1/guides/me",
        headers=_h(token),
        json=_payload(cities="Bishkek, Karakol", bio="Updated bio that is still long enough for validation requirements."),
    )
    assert r.status_code == 200
    assert r.json()["data"]["cities"] == "Bishkek, Karakol"


def test_guides_me_route_is_not_shadowed_returns_404_not_422(client, make_user):
    _, token = make_user()
    r = client.get("/api/v1/guides/me", headers=_h(token))
    assert r.status_code == 404, r.text
    assert r.json()["error"]["code"] == "guide_not_found"


def test_guides_me_get_after_create_and_public_route_still_works(client, make_user):
    user, token = make_user()

    r = client.post("/api/v1/guides/me", headers=_h(token), json=_payload())
    assert r.status_code == 201, r.text

    r = client.get("/api/v1/guides/me", headers=_h(token))
    assert r.status_code == 200, r.text
    assert r.json()["data"]["user_id"] == user["id"]

    r = client.get(f"/api/v1/guides/{user['id']}")
    assert r.status_code == 200, r.text
    assert r.json()["data"]["user_id"] == user["id"]


def test_user_cannot_update_another_users_guide_profile_via_me_endpoint(client, make_user):
    _, token_a = make_user()
    _, token_b = make_user()

    assert client.post("/api/v1/guides/me", headers=_h(token_a), json=_payload()).status_code == 201

    # User B has no profile; patching their /me must not affect user A and should 404.
    r = client.patch("/api/v1/guides/me", headers=_h(token_b), json=_payload(display_name="Bee"))
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "guide_not_found"


def test_anonymous_user_cannot_create_guide_profile(client):
    r = client.post("/api/v1/guides/me", json=_payload())
    assert r.status_code == 401


def test_user_cannot_create_more_than_one_guide_profile(client, make_user):
    _, token = make_user()
    assert client.post("/api/v1/guides/me", headers=_h(token), json=_payload()).status_code == 201
    r = client.post("/api/v1/guides/me", headers=_h(token), json=_payload(display_name="Second"))
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "guide_exists"


def test_list_guides_and_filters(client, make_user):
    _, t1 = make_user()
    _, t2 = make_user()

    assert (
        client.post(
            "/api/v1/guides/me",
            headers=_h(t1),
            json=_payload(
                display_name="Guide One",
                country_base="kg",
                cities="Bishkek",
                languages="en",
                bio="Guide bio long enough for validation in the test suite.",
            ),
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/v1/guides/me",
            headers=_h(t2),
            json=_payload(
                display_name="Guide Two",
                country_base="kz",
                cities="Almaty",
                languages="ru",
                bio="Another guide bio long enough for validation in the test suite.",
            ),
        ).status_code
        == 201
    )

    r = client.get("/api/v1/guides?country=kg")
    assert r.status_code == 200
    rows = r.json()["data"]
    assert len(rows) == 1
    assert rows[0]["country_base"] == "kg"


def test_admin_verifies_guide(client, make_user):
    user, token = make_user()
    _, admin = make_user(role="admin")

    client.post(
        "/api/v1/guides/me",
        headers=_h(token),
        json=_payload(
            display_name="Guide Verify",
            cities="Bishkek",
            languages="en",
            bio="Guide bio long enough for validation in the test suite.",
        ),
    )

    r = client.post(f"/api/v1/admin/guides/{user['id']}/verify", headers=_h(admin))
    assert r.status_code == 200

    r = client.get(f"/api/v1/guides/{user['id']}")
    assert r.status_code == 200
    assert r.json()["data"]["verified"] is True
    assert r.json()["data"]["profile"]["verification_status"] == "verified"

