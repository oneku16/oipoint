from __future__ import annotations

from uuid import UUID

from app.core.errors import APIError
from app.modules.guides.domain.entities import GuideProfile
from app.modules.guides.infra.repository import GuidesRepository


def upsert_guide_profile(
    *,
    repo: GuidesRepository,
    user_id: UUID,
    display_name: str,
    country_base: str,
    cities: str,
    languages: str,
    regions: str,
    years_of_experience: int | None,
    experience_items: str,
    certificates: str,
    bio: str,
    contact_links: str,
    contact_whatsapp: str,
    contact_phone: str,
) -> GuideProfile:
    country_base = (country_base or "").strip().lower()
    if country_base not in {"kz", "kg", "uz", "tj", "tm"}:
        raise APIError("invalid_country", "country_base must be one of: kz, kg, uz, tj, tm", 400)
    bio = (bio or "").strip()
    if len(bio) < 20:
        raise APIError("bio_too_short", "Bio must be at least 20 characters", 400)
    display_name = (display_name or "").strip()
    if len(display_name) < 2:
        raise APIError("display_name_too_short", "display_name must be at least 2 characters", 400)
    years_of_experience = years_of_experience if years_of_experience is None else int(years_of_experience)
    return repo.upsert_profile(
        user_id=user_id,
        display_name=display_name,
        country_base=country_base,
        cities=(cities or "").strip(),
        languages=(languages or "").strip(),
        regions=(regions or "").strip(),
        years_of_experience=years_of_experience,
        experience_items=(experience_items or "").strip(),
        certificates=(certificates or "").strip(),
        bio=bio,
        contact_links=(contact_links or "").strip(),
        contact_whatsapp=(contact_whatsapp or "").strip(),
        contact_phone=(contact_phone or "").strip(),
    )

