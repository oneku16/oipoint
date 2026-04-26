from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query, status

from app.core.deps import AdminUserDep, CurrentUserDep, DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.guides.api.schemas import (
    GuideDetailOut,
    GuideListItemOut,
    GuideProfileOut,
    GuideProfileUpsertIn,
)
from app.modules.guides.application.use_cases import upsert_guide_profile
from app.modules.guides.infra.repository import GuidesRepository
from app.modules.identity.infra.models import UserModel

guides_router = APIRouter(prefix="/guides", tags=["guides"])
admin_router = APIRouter(prefix="/admin/guides", tags=["admin"])
router = APIRouter()


def _trusted(*, verified: bool, reputation: int) -> bool:
    return verified or reputation >= 50


def _profile_out(profile) -> GuideProfileOut:
    return GuideProfileOut(
        user_id=profile.user_id,
        display_name=profile.display_name,
        country_base=profile.country_base,
        cities=profile.cities,
        languages=profile.languages,
        regions=profile.regions,
        years_of_experience=profile.years_of_experience,
        experience_items=profile.experience_items,
        certificates=profile.certificates,
        bio=profile.bio,
        contact_links=profile.contact_links,
        contact_whatsapp=profile.contact_whatsapp,
        contact_phone=profile.contact_phone,
        verification_status=profile.verification_status,
        verified=profile.verified,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


@guides_router.get("")
def list_guides(
    db: DBSession,
    country: str | None = Query(default=None),
    city: str | None = Query(default=None),
    language: str | None = Query(default=None),
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict:
    repo = GuidesRepository(db)
    profiles = repo.list_profiles(country=country, city=city, language=language, limit=limit, offset=offset)
    if not profiles:
        return envelope([])

    user_ids = [p.user_id for p in profiles]
    users = {
        u.id: u
        for u in db.query(UserModel).filter(UserModel.id.in_(user_ids)).all()
    }

    items: list[dict] = []
    for p in profiles:
        u = users.get(p.user_id)
        if not u:
            continue
        items.append(
            GuideListItemOut(
                user_id=u.id,
                name=u.name,
                role=u.role,
                reputation_score=u.reputation_score,
                verified=p.verified,
                trusted=_trusted(verified=p.verified, reputation=u.reputation_score),
                country_base=p.country_base,
                cities=p.cities,
                languages=p.languages,
            ).model_dump()
        )
    return envelope(items)


@guides_router.put("/me")
def upsert_me(payload: GuideProfileUpsertIn, db: DBSession, current: CurrentUserDep) -> dict:
    repo = GuidesRepository(db)
    profile = upsert_guide_profile(
        repo=repo,
        user_id=current.id,
        display_name=payload.display_name,
        country_base=payload.country_base,
        cities=payload.cities,
        languages=payload.languages,
        regions=payload.regions,
        years_of_experience=payload.years_of_experience,
        experience_items=payload.experience_items,
        certificates=payload.certificates,
        bio=payload.bio,
        contact_links=payload.contact_links,
        contact_whatsapp=payload.contact_whatsapp,
        contact_phone=payload.contact_phone,
    )
    db.commit()
    return envelope(_profile_out(profile).model_dump())


@guides_router.get("/me")
def get_me(db: DBSession, current: CurrentUserDep) -> dict:
    repo = GuidesRepository(db)
    profile = repo.get_profile(current.id)
    if not profile:
        raise APIError("guide_not_found", "Guide profile not found", 404)
    return envelope(_profile_out(profile).model_dump())


@guides_router.post("/me", status_code=status.HTTP_201_CREATED)
def create_me(payload: GuideProfileUpsertIn, db: DBSession, current: CurrentUserDep) -> dict:
    repo = GuidesRepository(db)
    if repo.get_profile(current.id):
        raise APIError("guide_exists", "Guide profile already exists", 409)
    profile = upsert_guide_profile(
        repo=repo,
        user_id=current.id,
        display_name=payload.display_name,
        country_base=payload.country_base,
        cities=payload.cities,
        languages=payload.languages,
        regions=payload.regions,
        years_of_experience=payload.years_of_experience,
        experience_items=payload.experience_items,
        certificates=payload.certificates,
        bio=payload.bio,
        contact_links=payload.contact_links,
        contact_whatsapp=payload.contact_whatsapp,
        contact_phone=payload.contact_phone,
    )
    db.commit()
    return envelope(_profile_out(profile).model_dump())


@guides_router.patch("/me")
def patch_me(payload: GuideProfileUpsertIn, db: DBSession, current: CurrentUserDep) -> dict:
    repo = GuidesRepository(db)
    if not repo.get_profile(current.id):
        raise APIError("guide_not_found", "Guide profile not found", 404)
    profile = upsert_guide_profile(
        repo=repo,
        user_id=current.id,
        display_name=payload.display_name,
        country_base=payload.country_base,
        cities=payload.cities,
        languages=payload.languages,
        regions=payload.regions,
        years_of_experience=payload.years_of_experience,
        experience_items=payload.experience_items,
        certificates=payload.certificates,
        bio=payload.bio,
        contact_links=payload.contact_links,
        contact_whatsapp=payload.contact_whatsapp,
        contact_phone=payload.contact_phone,
    )
    db.commit()
    return envelope(_profile_out(profile).model_dump())


@guides_router.get("/{user_id}")
def get_guide(user_id: UUID, db: DBSession) -> dict:
    repo = GuidesRepository(db)
    profile = repo.get_profile(user_id)
    if not profile:
        raise APIError("guide_not_found", "Guide profile not found", 404)
    u = db.get(UserModel, user_id)
    if not u:
        raise APIError("user_not_found", "User not found", 404)

    return envelope(
        GuideDetailOut(
            user_id=u.id,
            name=u.name,
            role=u.role,
            reputation_score=u.reputation_score,
            verified=profile.verified,
            trusted=_trusted(verified=profile.verified, reputation=u.reputation_score),
            profile=_profile_out(profile),
        ).model_dump()
    )


@admin_router.post("/{user_id}/verify")
def verify_guide(user_id: UUID, db: DBSession, admin: AdminUserDep) -> dict:
    repo = GuidesRepository(db)
    if not repo.get_profile(user_id):
        raise APIError("guide_not_found", "Guide profile not found", 404)
    repo.set_verified(user_id, True)
    db.commit()
    return envelope({"ok": True, "verified": True})


@admin_router.post("/{user_id}/unverify")
def unverify_guide(user_id: UUID, db: DBSession, admin: AdminUserDep) -> dict:
    repo = GuidesRepository(db)
    if not repo.get_profile(user_id):
        raise APIError("guide_not_found", "Guide profile not found", 404)
    repo.set_verified(user_id, False)
    db.commit()
    return envelope({"ok": True, "verified": False})


router.include_router(guides_router)
router.include_router(admin_router)

