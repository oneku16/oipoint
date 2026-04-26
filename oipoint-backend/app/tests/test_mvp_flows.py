"""Critical public MVP read flows: guide pages and cross-domain search."""

from __future__ import annotations

from uuid import UUID


def _h(token: str) -> dict[str, str]:
    return {"authorization": f"Bearer {token}"}


def test_guide_articles_list_and_country_filter(client, make_user):
    user, _ = make_user()

    from app.core.db import SessionLocal
    from app.modules.guide.infra.models import GuideArticleModel

    with SessionLocal() as session:
        session.add_all(
            [
                GuideArticleModel(
                    country="Kyrgyzstan",
                    city="Bishkek",
                    category="transport",
                    title="Bishkek airport to city",
                    content="Use official taxis or the city bus for the cheapest transfer.",
                    author_id=UUID(user["id"]),
                ),
                GuideArticleModel(
                    country="Uzbekistan",
                    city="Tashkent",
                    category="visa",
                    title="Uzbekistan e-visa basics",
                    content="Apply online and keep a printed copy with your passport.",
                    author_id=UUID(user["id"]),
                ),
            ]
        )
        session.commit()

    r = client.get("/api/v1/guide?country=Kyrgyzstan")
    assert r.status_code == 200
    rows = r.json()["data"]
    assert len(rows) == 1
    assert rows[0]["title"] == "Bishkek airport to city"

    countries = client.get("/api/v1/guide/countries").json()["data"]
    assert "Kyrgyzstan" in countries
    assert "Uzbekistan" in countries


def test_search_returns_threads_guides_and_catalog(client, make_user):
    user, token = make_user()

    thread_id = client.post(
        "/api/v1/threads",
        headers=_h(token),
        json={
            "title": "Ala Kul trekking conditions",
            "body": "How much snow remains on the Ala Kul pass in July?",
            "country": "kg",
            "city": "Karakol",
            "tags": ["trekking"],
        },
    ).json()["data"]["id"]

    business_id = client.post(
        "/api/v1/catalog",
        headers=_h(token),
        json={
            "catalog_kind": "service",
            "type": "tour_guide",
            "name": "Ala Kul Trek Guides",
            "description": "Local guides for Ala Kul and Karakol valley routes.",
            "country": "kg",
            "city": "Karakol",
        },
    ).json()["data"]["id"]

    from app.core.db import SessionLocal
    from app.modules.guide.infra.models import GuideArticleModel

    with SessionLocal() as session:
        session.add(
            GuideArticleModel(
                country="Kyrgyzstan",
                city="Karakol",
                category="routes",
                title="Ala Kul route planning",
                content="Plan acclimatization and carry warm layers for the pass.",
                author_id=UUID(user["id"]),
            )
        )
        session.commit()

    # Simulate a stale/missing tsvector (e.g. worker down) — search should still match via ILIKE.
    from sqlalchemy import update
    from app.modules.catalog.infra.models import BusinessModel
    from app.modules.forum.infra.models import ThreadModel

    with SessionLocal() as session:
        session.execute(
            update(ThreadModel).where(ThreadModel.id == thread_id).values(search_vector=None)
        )
        session.execute(
            update(BusinessModel)
            .where(BusinessModel.id == business_id)
            .values(search_vector=None)
        )
        session.commit()

    r = client.get("/api/v1/search?q=Ala%20Kul&scope=all")
    assert r.status_code == 200
    hits = r.json()["data"]["hits"]
    hit_keys = {(h["kind"], h["id"]) for h in hits}
    assert ("thread", thread_id) in hit_keys
    assert ("business", business_id) in hit_keys
    assert any(h["kind"] == "guide" and h["title"] == "Ala Kul route planning" for h in hits)
    assert any(
        h["kind"] == "business" and h["id"] == business_id and h.get("catalog_kind") == "service"
        for h in hits
    )
