"""Catalog HTTP routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query, status
from typing import Literal

from app.core.deps import CurrentUserDep, DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.catalog.api.schemas import (
    BusinessCreateIn,
    BusinessDetailOut,
    BusinessOut,
    BusinessUpdateIn,
    ReviewCreateIn,
    ReviewOut,
)
from app.modules.catalog.application.country import normalize_catalog_country
from app.modules.catalog.application.use_cases import create_business, post_review, update_business
from app.modules.catalog.domain.entities import (
    Business,
    CatalogKind,
    CatalogType,
    Review,
    type_allowed_for_kind,
)
from app.modules.catalog.infra.repository import CatalogRepository
from app.workers.queue import enqueue

router = APIRouter(prefix="/catalog", tags=["catalog"])


def _business_out(b: Business) -> BusinessOut:
    return BusinessOut(
        id=b.id,
        catalog_kind=b.catalog_kind.value,
        type=b.type.value,
        name=b.name,
        description=b.description,
        country=b.country,
        city=b.city,
        address=b.address,
        contact_phone=b.contact_phone,
        contact_whatsapp=b.contact_whatsapp,
        website=b.website,
        price_range=b.price_range,
        latitude=b.latitude,
        longitude=b.longitude,
        verified=b.verified,
        verified_at=b.verified_at,
        created_by=b.created_by,
        created_at=b.created_at,
        rating_avg=round(b.rating_avg, 2),
        rating_count=b.rating_count,
    )


def _review_out(r: Review, *, is_owner_review: bool) -> ReviewOut:
    return ReviewOut(
        id=r.id,
        business_id=r.business_id,
        user_id=r.user_id,
        is_owner_review=is_owner_review,
        rating=r.rating,
        content=r.content,
        created_at=r.created_at,
    )


_LEGACY_TYPE_MAP: dict[str, CatalogType] = {
    "guide": CatalogType.TOUR_GUIDE,
    "hotel": CatalogType.ACCOMMODATION,
    "rental": CatalogType.CAR_RENTAL,
}


def _parse_type(raw: str | None) -> CatalogType | None:
    if not raw:
        return None
    if raw in _LEGACY_TYPE_MAP:
        return _LEGACY_TYPE_MAP[raw]
    try:
        return CatalogType(raw)
    except ValueError as exc:
        raise APIError("invalid_type", f"Unknown catalog type '{raw}'", 400) from exc


@router.get("")
def list_businesses(
    db: DBSession,
    catalog_kind: Literal["place", "service"] | None = Query(default=None),
    country: str | None = Query(default=None),
    city: str | None = Query(default=None),
    type: str | None = Query(default=None),
    verified: bool | None = Query(default=None),
    verified_only: bool | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict:
    repo = CatalogRepository(db)
    kind_value = CatalogKind(catalog_kind) if catalog_kind else None
    verified_value = verified_only if verified_only is not None else verified
    items = repo.list_businesses(
        catalog_kind=kind_value,
        country=normalize_catalog_country(country),
        city=city,
        type=_parse_type(type),
        verified=verified_value,
        q=q,
        limit=limit,
        offset=offset,
    )
    return envelope([_business_out(b).model_dump() for b in items])


@router.get("/mine")
def list_mine(db: DBSession, current: CurrentUserDep, limit: int = Query(default=30, ge=1, le=100), offset: int = Query(default=0, ge=0)) -> dict:
    repo = CatalogRepository(db)
    items = repo.list_owned_businesses(current.id, limit=limit, offset=offset)
    return envelope([_business_out(b).model_dump() for b in items])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_business_route(
    payload: BusinessCreateIn, db: DBSession, current: CurrentUserDep
) -> dict:
    type_value = _parse_type(payload.type) or CatalogType.OTHER
    kind_value = CatalogKind(payload.catalog_kind)
    if not type_allowed_for_kind(kind_value, type_value):
        raise APIError("invalid_type_for_kind", "Type is not allowed for this catalog_kind", 400)
    creator_id = current.id
    repo = CatalogRepository(db)
    business = create_business(
        repo=repo,
        creator_id=creator_id,
        catalog_kind=kind_value,
        type=type_value,
        name=payload.name,
        description=payload.description,
        country=payload.country,
        city=payload.city,
        address=payload.address,
        contact_phone=payload.contact_phone,
        contact_whatsapp=payload.contact_whatsapp,
        website=payload.website,
        price_range=payload.price_range,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.commit()
    enqueue("reindex_search", "business", str(business.id))
    return envelope(_business_out(business).model_dump())


@router.get("/{business_id}")
def get_business(business_id: UUID, db: DBSession) -> dict:
    repo = CatalogRepository(db)
    business = repo.get_business(business_id)
    if not business:
        raise APIError("business_not_found", "Business not found", 404)
    repo.increment_views(business_id)
    db.commit()
    reviews = repo.list_reviews(business_id)
    return envelope(
        BusinessDetailOut(
            business=_business_out(business),
            reviews=[
                _review_out(
                    r,
                    is_owner_review=bool(
                        business.created_by and business.created_by == r.user_id
                    ),
                )
                for r in reviews
            ],
        ).model_dump()
    )


@router.post("/{business_id}/contact-click")
def track_contact_click(business_id: UUID, db: DBSession) -> dict:
    repo = CatalogRepository(db)
    if not repo.increment_contact_click(business_id):
        raise APIError("business_not_found", "Business not found", 404)
    db.commit()
    return envelope({"ok": True})


@router.patch("/{business_id}")
def update_business_route(
    business_id: UUID, payload: BusinessUpdateIn, db: DBSession, current: CurrentUserDep
) -> dict:
    repo = CatalogRepository(db)
    type_value = _parse_type(payload.type) if payload.type is not None else None
    business = update_business(
        repo=repo,
        business_id=business_id,
        owner_id=current.id,
        type=type_value,
        name=payload.name,
        description=payload.description,
        country=payload.country,
        city=payload.city,
        address=payload.address,
        contact_phone=payload.contact_phone,
        contact_whatsapp=payload.contact_whatsapp,
        website=payload.website,
        price_range=payload.price_range,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.commit()
    enqueue("reindex_search", "business", str(business.id))
    return envelope(_business_out(business).model_dump())


@router.post("/{business_id}/reviews", status_code=status.HTTP_201_CREATED)
def create_review_route(
    business_id: UUID,
    payload: ReviewCreateIn,
    db: DBSession,
    current: CurrentUserDep,
) -> dict:
    repo = CatalogRepository(db)
    review = post_review(
        repo=repo,
        business_id=business_id,
        user_id=current.id,
        rating=payload.rating,
        content=payload.content,
    )
    db.commit()
    enqueue("recalc_reputation", str(current.id))
    business = repo.get_business(business_id)
    is_owner = bool(business and business.created_by and business.created_by == review.user_id)
    return envelope(_review_out(review, is_owner_review=is_owner).model_dump())
