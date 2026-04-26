from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class GuideProfile:
    user_id: UUID
    display_name: str
    country_base: str
    cities: str
    languages: str
    regions: str
    years_of_experience: int | None
    experience_items: str
    certificates: str
    bio: str
    contact_links: str
    contact_whatsapp: str
    contact_phone: str
    verification_status: str
    verified: bool
    created_at: datetime
    updated_at: datetime

