"""Catalog domain entities."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class CatalogKind(StrEnum):
    PLACE = "place"
    SERVICE = "service"


class CatalogType(StrEnum):
    # Places
    RESTAURANT = "restaurant"
    CAFE = "cafe"
    NATURAL_LOCATION = "natural_location"
    LANDMARK = "landmark"
    ATTRACTION = "attraction"
    MUSEUM = "museum"
    HISTORICAL_SITE = "historical_site"
    OTHER = "other"

    # Services
    TOUR = "tour"
    TOUR_GUIDE = "tour_guide"
    TOUR_FIRM = "tour_firm"
    YURT_STAY = "yurt_stay"
    CAR_RENTAL = "car_rental"
    HORSE_RENTAL = "horse_rental"
    TRANSPORT = "transport"
    ACCOMMODATION = "accommodation"
    EXPERIENCE = "experience"


PLACE_TYPES: set[CatalogType] = {
    CatalogType.RESTAURANT,
    CatalogType.CAFE,
    CatalogType.NATURAL_LOCATION,
    CatalogType.LANDMARK,
    CatalogType.ATTRACTION,
    CatalogType.MUSEUM,
    CatalogType.HISTORICAL_SITE,
    CatalogType.OTHER,
}

SERVICE_TYPES: set[CatalogType] = {
    CatalogType.TOUR,
    CatalogType.TOUR_GUIDE,
    CatalogType.TOUR_FIRM,
    CatalogType.YURT_STAY,
    CatalogType.CAR_RENTAL,
    CatalogType.HORSE_RENTAL,
    CatalogType.TRANSPORT,
    CatalogType.ACCOMMODATION,
    CatalogType.EXPERIENCE,
    CatalogType.OTHER,
}


def type_allowed_for_kind(kind: CatalogKind, type: CatalogType) -> bool:
    return type in (PLACE_TYPES if kind == CatalogKind.PLACE else SERVICE_TYPES)


@dataclass(slots=True)
class Business:
    id: UUID
    catalog_kind: CatalogKind
    type: CatalogType
    name: str
    description: str
    country: str
    city: str | None
    address: str | None
    contact_phone: str | None
    contact_whatsapp: str | None
    website: str | None
    price_range: str | None
    latitude: float | None
    longitude: float | None
    verified: bool
    verified_at: datetime | None
    created_by: UUID | None
    created_at: datetime
    rating_avg: float = 0.0
    rating_count: int = 0


@dataclass(slots=True)
class Review:
    id: UUID
    business_id: UUID
    user_id: UUID
    rating: int
    content: str
    created_at: datetime
