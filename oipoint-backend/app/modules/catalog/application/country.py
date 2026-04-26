"""Country normalization helpers for the Catalog module.

We accept both ISO-2 codes (kz/kg/uz/tj/tm) and legacy display names
("Kyrgyzstan", etc.) in query filters, and normalize to ISO-2 internally.
"""

from __future__ import annotations


ISO2_COUNTRIES = {"kz", "kg", "uz", "tj", "tm"}

COUNTRY_ALIASES: dict[str, str] = {
    "kazakhstan": "kz",
    "kyrgyzstan": "kg",
    "uzbekistan": "uz",
    "tajikistan": "tj",
    "turkmenistan": "tm",
}


def normalize_catalog_country(raw: str | None) -> str | None:
    """Normalize a user-supplied country filter to ISO-2.

    - None / "" / "all" => None (no filter)
    - ISO-2 codes => lowercased ISO-2
    - legacy names => mapped ISO-2
    - unknown values => lower+trim (preserves existing behavior for custom inputs)
    """
    if raw is None:
        return None
    v = raw.strip().lower()
    if not v or v == "all":
        return None
    if v in ISO2_COUNTRIES:
        return v
    return COUNTRY_ALIASES.get(v, v)

