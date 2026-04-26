"""Admin analytics endpoints (internal only)."""

from __future__ import annotations


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


def test_admin_analytics_requires_admin(client, make_user):
    _, user_token = make_user()
    _, mod_token = make_user(role="moderator")
    _, admin_token = make_user(role="admin")

    # anonymous unauthorized
    r = client.get("/api/v1/admin/analytics/overview")
    assert r.status_code == 401

    # regular user forbidden
    r = client.get("/api/v1/admin/analytics/overview", headers=_h(user_token))
    assert r.status_code == 403

    # moderator forbidden (analytics is strict admin-only)
    r = client.get("/api/v1/admin/analytics/overview", headers=_h(mod_token))
    assert r.status_code == 403

    # admin allowed and empty DB-safe
    r = client.get("/api/v1/admin/analytics/overview", headers=_h(admin_token))
    assert r.status_code == 200
    data = r.json()["data"]
    assert "total_users" in data


def test_admin_analytics_endpoints_return_data(client, make_user):
    _, admin_token = make_user(role="admin")

    for path in (
        "/api/v1/admin/analytics/overview",
        "/api/v1/admin/analytics/activity",
        "/api/v1/admin/analytics/locations",
        "/api/v1/admin/analytics/services",
        "/api/v1/admin/analytics/forum",
        "/api/v1/admin/analytics/guides",
    ):
        r = client.get(path, headers=_h(admin_token))
        assert r.status_code == 200, (path, r.text)

