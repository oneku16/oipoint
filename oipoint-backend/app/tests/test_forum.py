"""Forum flows: thread creation, answer, vote, accept."""

from __future__ import annotations


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


def test_create_thread_and_list(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/threads",
        headers=_h(token),
        json={
            "title": "Where to find good plov in Bukhara?",
            "body": "Looking for local recommendations rather than tourist spots.",
            "country": "uz",
            "city": "Bukhara",
            "tags": ["food", "uzbekistan"],
        },
    )
    assert r.status_code == 201, r.text
    thread = r.json()["data"]
    assert thread["title"].startswith("Where to find")
    assert {"food", "uzbekistan"}.issubset({t["slug"] for t in thread["tags"]})

    r = client.get("/api/v1/threads?country=uz")
    assert r.status_code == 200
    rows = r.json()["data"]
    assert any(row["id"] == thread["id"] for row in rows)


def test_post_answer_then_accept(client, make_user):
    _, asker_token = make_user()
    _, helper_token = make_user()

    thread_id = client.post(
        "/api/v1/threads",
        headers=_h(asker_token),
        json={
            "title": "How long does the Pamir Highway take?",
            "body": "Driving from Khorog to Osh next month.",
            "country": "tj",
            "city": None,
            "tags": ["pamir"],
        },
    ).json()["data"]["id"]

    r = client.post(
        f"/api/v1/threads/{thread_id}/answers",
        headers=_h(helper_token),
        json={"body": "Three days minimum if you stop at Yashilkul and Murghab."},
    )
    assert r.status_code == 201, r.text
    answer_id = r.json()["data"]["id"]

    # Helper cannot accept their own answer (only thread author can).
    r = client.post(f"/api/v1/answers/{answer_id}/accept", headers=_h(helper_token))
    assert r.status_code == 403

    r = client.post(f"/api/v1/answers/{answer_id}/accept", headers=_h(asker_token))
    assert r.status_code == 200

    r = client.get(f"/api/v1/threads/{thread_id}")
    detail = r.json()["data"]
    assert detail["thread"]["has_accepted_answer"] is True
    assert any(a["is_accepted"] for a in detail["answers"])


def test_vote_thread_blocks_self_vote(client, make_user):
    _, author_token = make_user()
    _, voter_token = make_user()

    thread_id = client.post(
        "/api/v1/threads",
        headers=_h(author_token),
        json={
            "title": "Visa-free countries for Kazakhstan in 2026",
            "body": "Looking for an updated list of bilateral visa-free agreements.",
            "country": "kz",
            "city": "Astana",
            "tags": [],
        },
    ).json()["data"]["id"]

    # Author voting on own thread is rejected.
    r = client.post(f"/api/v1/threads/{thread_id}/vote", headers=_h(author_token), json={"value": 1})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "self_vote"

    r = client.post(f"/api/v1/threads/{thread_id}/vote", headers=_h(voter_token), json={"value": 1})
    assert r.status_code == 200

    detail = client.get(f"/api/v1/threads/{thread_id}").json()["data"]
    assert detail["thread"]["upvotes"] == 1


def test_create_thread_rejects_non_iso_country(client, make_user):
    _, token = make_user()
    r = client.post(
        "/api/v1/threads",
        headers=_h(token),
        json={
            "title": "Country validation test thread",
            "body": "Body long enough to satisfy validators.",
            "country": "Kazakhstan",
            "city": None,
            "tags": [],
        },
    )
    assert r.status_code == 422
