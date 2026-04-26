from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.guides.domain.entities import GuideProfile
from app.modules.guides.infra.models import GuideProfileModel
from app.modules.identity.domain.entities import Role
from app.modules.identity.infra.models import UserModel


def _to_profile(m: GuideProfileModel) -> GuideProfile:
    return GuideProfile(
        user_id=m.user_id,
        display_name=m.display_name,
        country_base=m.country_base,
        cities=m.cities,
        languages=m.languages,
        regions=m.regions,
        years_of_experience=m.years_of_experience,
        experience_items=m.experience_items,
        certificates=m.certificates,
        bio=m.bio,
        contact_links=m.contact_links,
        contact_whatsapp=m.contact_whatsapp,
        contact_phone=m.contact_phone,
        verification_status=m.verification_status,
        verified=m.verified,
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


class GuidesRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def upsert_profile(
        self,
        *,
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
        existing = self.s.get(GuideProfileModel, user_id)
        if existing:
            existing.display_name = display_name
            existing.country_base = country_base
            existing.cities = cities
            existing.languages = languages
            existing.regions = regions
            existing.years_of_experience = years_of_experience
            existing.experience_items = experience_items
            existing.certificates = certificates
            existing.bio = bio
            existing.contact_links = contact_links
            existing.contact_whatsapp = contact_whatsapp
            existing.contact_phone = contact_phone
            existing.updated_at = datetime.now(UTC)
            self.s.flush()
            return _to_profile(existing)

        m = GuideProfileModel(
            user_id=user_id,
            display_name=display_name,
            country_base=country_base,
            cities=cities,
            languages=languages,
            regions=regions,
            years_of_experience=years_of_experience,
            experience_items=experience_items,
            certificates=certificates,
            bio=bio,
            contact_links=contact_links,
            contact_whatsapp=contact_whatsapp,
            contact_phone=contact_phone,
            verification_status="unverified",
            verified=False,
        )
        self.s.add(m)
        # Promote user role to guide (single auth system; guides are Users).
        self.s.execute(update(UserModel).where(UserModel.id == user_id).values(role=Role.GUIDE.value))
        self.s.flush()
        return _to_profile(m)

    def get_profile(self, user_id: UUID) -> GuideProfile | None:
        m = self.s.get(GuideProfileModel, user_id)
        return _to_profile(m) if m else None

    def set_verified(self, user_id: UUID, verified: bool) -> bool:
        result = self.s.execute(
            update(GuideProfileModel)
            .where(GuideProfileModel.user_id == user_id)
            .values(
                verified=verified,
                verification_status=("verified" if verified else "unverified"),
            )
        )
        return bool(result.rowcount)

    def list_profiles(
        self,
        *,
        country: str | None = None,
        city: str | None = None,
        language: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[GuideProfile]:
        stmt = select(GuideProfileModel)
        if country:
            stmt = stmt.where(GuideProfileModel.country_base == country)
        if city:
            stmt = stmt.where(GuideProfileModel.cities.ilike(f"%{city}%"))
        if language:
            stmt = stmt.where(GuideProfileModel.languages.ilike(f"%{language}%"))
        stmt = stmt.order_by(GuideProfileModel.verified.desc(), GuideProfileModel.updated_at.desc()).limit(limit).offset(offset)
        rows = self.s.scalars(stmt).all()
        return [_to_profile(r) for r in rows]

