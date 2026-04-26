"""Moderation: admin verifies a business and deletes a thread."""

from __future__ import annotations

from uuid import uuid4


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


def test_admin_verifies_business(client, make_user):
    _, owner_token = make_user()
    _, admin_token = make_user(role="admin")

    bid = client.post(
        "/api/v1/catalog",
        headers=_h(owner_token),
        json={
            "catalog_kind": "service",
            "type": "accommodation",
            "name": "Karakol Mountain Inn",
            "description": "Family-run mountain inn near Karakol with hot showers.",
            "country": "kg",
            "city": "Karakol",
        },
    ).json()["data"]["id"]

    detail = client.get(f"/api/v1/catalog/{bid}").json()["data"]
    assert detail["business"]["verified"] is False

    r = client.post(
        f"/api/v1/admin/businesses/{bid}/verify", headers=_h(admin_token)
    )
    assert r.status_code == 200

    detail = client.get(f"/api/v1/catalog/{bid}").json()["data"]
    assert detail["business"]["verified"] is True


def test_admin_deletes_thread(client, make_user):
    _, author_token = make_user()
    _, admin_token = make_user(role="admin")
    thread_id = client.post(
        "/api/v1/threads",
        headers=_h(author_token),
        json={
            "title": "Spam thread title that should be removed",
            "body": "This thread will be removed by an admin in the test below.",
            "country": None,
            "city": None,
            "tags": [],
        },
    ).json()["data"]["id"]

    r = client.delete(f"/api/v1/admin/threads/{thread_id}", headers=_h(admin_token))
    assert r.status_code == 200

    r = client.get(f"/api/v1/threads/{thread_id}")
    assert r.status_code == 404


def test_admin_can_trigger_search_reindex(client, make_user):
    _, admin_token = make_user(role="admin")
    r = client.post("/api/v1/admin/search/reindex", headers=_h(admin_token))
    assert r.status_code == 200
    assert r.json()["data"]["ok"] is True


def test_admin_delete_thread_removes_answer_votes(client, make_user):
    _, author_token = make_user()
    _, voter_token = make_user()
    _, admin_token = make_user(role="admin")

    thread_id = client.post(
        "/api/v1/threads",
        headers=_h(author_token),
        json={
            "title": "Thread that will be deleted by admin",
            "body": "This thread exists so we can create an answer and vote it.",
            "country": None,
            "city": None,
            "tags": [],
        },
    ).json()["data"]["id"]

    answer_id = client.post(
        f"/api/v1/threads/{thread_id}/answers",
        headers=_h(author_token),
        json={"body": "An answer that will be deleted with its thread."},
    ).json()["data"]["id"]

    r = client.post(
        f"/api/v1/answers/{answer_id}/vote",
        headers=_h(voter_token),
        json={"value": 1},
    )
    assert r.status_code == 200

    from app.core.db import SessionLocal
    from app.modules.forum.domain.entities import VoteTarget
    from app.modules.forum.infra.models import VoteModel

    with SessionLocal() as s:
        assert (
            s.query(VoteModel)
            .filter(VoteModel.target_type == VoteTarget.ANSWER.value, VoteModel.target_id == answer_id)
            .count()
            == 1
        )

    r = client.delete(f"/api/v1/admin/threads/{thread_id}", headers=_h(admin_token))
    assert r.status_code == 200

    with SessionLocal() as s:
        assert (
            s.query(VoteModel)
            .filter(VoteModel.target_type == VoteTarget.ANSWER.value, VoteModel.target_id == answer_id)
            .count()
            == 0
        )


def test_user_files_report_admin_resolves(client, make_user):
    _, reporter = make_user()
    _, admin_token = make_user(role="admin")

    # Need a valid target to report; create a thread by another user.
    _, author = make_user()
    thread_id = client.post(
        "/api/v1/threads",
        headers=_h(author),
        json={
            "title": "Allegedly inaccurate visa info post",
            "body": "Body text long enough to satisfy validators.",
            "country": "uz",
            "city": None,
            "tags": [],
        },
    ).json()["data"]["id"]

    r = client.post(
        "/api/v1/reports",
        headers=_h(reporter),
        json={
            "target_type": "thread",
            "target_id": thread_id,
            "reason": "Outdated info — visa fee is wrong.",
        },
    )
    assert r.status_code == 201
    report_id = r.json()["data"]["id"]

    open_reports = client.get(
        "/api/v1/admin/reports?status=open", headers=_h(admin_token)
    ).json()["data"]
    assert any(rp["id"] == report_id for rp in open_reports)

    r = client.post(
        f"/api/v1/admin/reports/{report_id}/resolve",
        headers=_h(admin_token),
        json={"status": "resolved"},
    )
    assert r.status_code == 200
    assert r.json()["data"]["status"] == "resolved"


def test_report_rejects_missing_targets(client, make_user):
    _, reporter = make_user()

    for target_type, code in [
        ("thread", "thread_not_found"),
        ("answer", "answer_not_found"),
        ("business", "business_not_found"),
        ("review", "review_not_found"),
    ]:
        r = client.post(
            "/api/v1/reports",
            headers=_h(reporter),
            json={
                "target_type": target_type,
                "target_id": str(uuid4()),
                "reason": "This target should not exist.",
            },
        )
        assert r.status_code == 404
        assert r.json()["error"]["code"] == code
