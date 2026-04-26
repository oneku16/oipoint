"""Auth flows: register, login, refresh rotation, role guard."""

from __future__ import annotations


def test_register_login_me_full_flow(client):
    payload = {"email": "x@example.com", "name": "Xavier", "password": "longenough"}
    r = client.post("/api/v1/auth/register", json=payload)
    assert r.status_code == 201, r.text
    body = r.json()["data"]
    assert body["user"]["email"] == "x@example.com"
    assert body["tokens"]["access_token"]
    assert body["tokens"]["refresh_token"]

    r = client.post(
        "/api/v1/auth/login", json={"email": "x@example.com", "password": "longenough"}
    )
    assert r.status_code == 200
    access = r.json()["data"]["tokens"]["access_token"]

    r = client.get("/api/v1/auth/me", headers={"authorization": f"Bearer {access}"})
    assert r.status_code == 200
    assert r.json()["data"]["email"] == "x@example.com"


def test_register_rejects_short_password(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "y@example.com", "name": "Y", "password": "short"},
    )
    assert r.status_code == 422


def test_register_rejects_duplicate_email(client):
    payload = {"email": "dup@example.com", "name": "Dup", "password": "longenough"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    r = client.post("/api/v1/auth/register", json=payload)
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "email_taken"


def test_login_rejects_bad_password(client):
    payload = {"email": "z@example.com", "name": "Zoe", "password": "longenough"}
    client.post("/api/v1/auth/register", json=payload)
    r = client.post(
        "/api/v1/auth/login", json={"email": "z@example.com", "password": "wrong-password"}
    )
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "invalid_credentials"


def test_refresh_rotates_and_blocks_reuse(client):
    payload = {"email": "r@example.com", "name": "Roe", "password": "longenough"}
    body = client.post("/api/v1/auth/register", json=payload).json()["data"]
    refresh = body["tokens"]["refresh_token"]

    r = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 200
    new_refresh = r.json()["data"]["tokens"]["refresh_token"]
    assert new_refresh != refresh

    # Reusing the original (revoked) refresh token must be rejected.
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 401
    assert r.json()["error"]["code"] in {"refresh_reuse", "invalid_refresh_token"}


def test_admin_endpoint_blocks_regular_user(client, make_user):
    _, token = make_user()
    r = client.get(
        "/api/v1/admin/reports", headers={"authorization": f"Bearer {token}"}
    )
    assert r.status_code == 403


def test_admin_endpoint_accepts_admin(client, make_user):
    _, token = make_user(role="admin")
    r = client.get(
        "/api/v1/admin/reports", headers={"authorization": f"Bearer {token}"}
    )
    assert r.status_code == 200
