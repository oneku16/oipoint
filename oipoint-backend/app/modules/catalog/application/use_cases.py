"""Catalog use cases."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.core.errors import APIError
from app.modules.catalog.application.country import normalize_catalog_country, ISO2_COUNTRIES
from app.modules.catalog.domain.entities import (
    Business,
    CatalogKind,
    CatalogType,
    Review,
    type_allowed_for_kind,
)
from app.modules.catalog.infra.repository import CatalogRepository


def create_business(
    *,
    repo: CatalogRepository,
    creator_id: UUID | None,
    catalog_kind: CatalogKind,
    type: CatalogType,
    name: str,
    description: str,
    country: str,
    city: str | None,
    address: str | None,
    contact_phone: str | None,
    contact_whatsapp: str | None,
    website: str | None,
    price_range: str | None,
    latitude: float | None,
    longitude: float | None,
) -> Business:
    name = name.strip()
    description = description.strip()
    country = normalize_catalog_country(country) or ""
    if len(name) < 2:
        raise APIError("name_too_short", "Name must be at least 2 characters", 400)
    if len(description) < 20:
        raise APIError("description_too_short", "Description must be at least 20 characters", 400)
    if len(country) < 2:
        raise APIError("country_required", "Country is required", 400)
    if country not in ISO2_COUNTRIES:
        raise APIError("invalid_country", "Country must be ISO-2 code (kz/kg/uz/tj/tm)", 400)
    if not type_allowed_for_kind(catalog_kind, type):
        raise APIError("invalid_type_for_kind", "Type is not allowed for this catalog_kind", 400)
    return repo.add_business(
        Business(
            id=uuid4(),
            catalog_kind=catalog_kind,
            type=type,
            name=name,
            description=description,
            country=country,
            city=city.strip() if city else None,
            address=address.strip() if address else None,
            contact_phone=contact_phone.strip() if contact_phone else None,
            contact_whatsapp=contact_whatsapp.strip() if contact_whatsapp else None,
            website=website.strip() if website else None,
            price_range=price_range.strip() if price_range else None,
            latitude=latitude,
            longitude=longitude,
            verified=False,
            verified_at=None,
            created_by=creator_id,
            created_at=datetime.now(UTC),
        )
    )


def update_business(
    *,
    repo: CatalogRepository,
    business_id: UUID,
    owner_id: UUID,
    type: CatalogType | None,
    name: str | None,
    description: str | None,
    country: str | None,
    city: str | None,
    address: str | None,
    contact_phone: str | None,
    contact_whatsapp: str | None,
    website: str | None,
    price_range: str | None,
    latitude: float | None,
    longitude: float | None,
) -> Business:
    if name is not None:
        name = name.strip()
        if len(name) < 2:
            raise APIError("name_too_short", "Name must be at least 2 characters", 400)
    if description is not None:
        description = description.strip()
        if len(description) < 20:
            raise APIError("description_too_short", "Description must be at least 20 characters", 400)
    if country is not None:
        country = normalize_catalog_country(country)
        if country is None or country not in ISO2_COUNTRIES:
            raise APIError("invalid_country", "Country must be ISO-2 code (kz/kg/uz/tj/tm)", 400)

    # Enforce type↔kind compatibility when changing type.
    if type is not None:
        current = repo.get_business(business_id)
        if not current:
            raise APIError("business_not_found", "Business not found", 404)
        if not type_allowed_for_kind(current.catalog_kind, type):
            raise APIError("invalid_type_for_kind", "Type is not allowed for this catalog_kind", 400)

    updated = repo.update_business_owned(
        business_id=business_id,
        owner_id=owner_id,
        type=type,
        name=name,
        description=description,
        country=country,
        city=city.strip() if city else ("" if city == "" else None),
        address=address.strip() if address else ("" if address == "" else None),
        contact_phone=contact_phone.strip() if contact_phone else ("" if contact_phone == "" else None),
        contact_whatsapp=contact_whatsapp.strip() if contact_whatsapp else ("" if contact_whatsapp == "" else None),
        website=website.strip() if website else ("" if website == "" else None),
        price_range=price_range.strip() if price_range else ("" if price_range == "" else None),
        latitude=latitude,
        longitude=longitude,
    )
    if not updated:
        raise APIError("forbidden", "Only the business owner can edit this listing", 403)
    return updated


def post_review(
    *,
    repo: CatalogRepository,
    business_id: UUID,
    user_id: UUID,
    rating: int,
    content: str,
) -> Review:
    if rating < 1 or rating > 5:
        raise APIError("invalid_rating", "Rating must be between 1 and 5", 400)
    content = content.strip()
    if len(content) < 10:
        raise APIError("review_too_short", "Review must be at least 10 characters", 400)
    if not repo.get_business(business_id):
        raise APIError("business_not_found", "Business not found", 404)
    if repo.review_by_user(business_id, user_id):
        raise APIError("review_exists", "You have already reviewed this business", 409)
    return repo.add_review(
        Review(
            id=uuid4(),
            business_id=business_id,
            user_id=user_id,
            rating=rating,
            content=content,
            created_at=datetime.now(UTC),
        )
    )
