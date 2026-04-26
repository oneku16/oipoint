"""Idempotent demo seed for OiPoint.

Run via `make seed` (which executes `uv run python seed.py`).
Calling it twice is safe — it skips rows that already exist.
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import select, text

from app.core.db import SessionLocal
from app.core.security import hash_password
from app.modules.catalog.infra.models import BusinessModel, ReviewModel
from app.modules.forum.infra.models import (
    AnswerModel,
    TagModel,
    ThreadModel,
    ThreadTagModel,
    VoteModel,
)
from app.modules.guide.infra.models import GuideArticleModel
from app.modules.identity.infra.models import UserModel
from app.modules.reputation.application.scoring import BADGE_CATALOGUE
from app.modules.reputation.application.use_cases import recalc_user_reputation
from app.modules.reputation.infra.models import BadgeModel
from app.modules.reputation.infra.repository import ReputationRepository

# ----- demo users -----

USERS: list[dict] = [
    {
        "id": UUID("00000000-0000-0000-0000-000000000001"),
        "email": "admin@oipoint.dev",
        "name": "Aizada Admin",
        "password": "admin12345",
        "role": "admin",
    },
    {
        "id": UUID("00000000-0000-0000-0000-000000000002"),
        "email": "nurlan@oipoint.dev",
        "name": "Nurlan Local",
        "password": "demo12345",
        "role": "user",
    },
    {
        "id": UUID("00000000-0000-0000-0000-000000000003"),
        "email": "dilnoza@oipoint.dev",
        "name": "Dilnoza Guide",
        "password": "demo12345",
        "role": "user",
    },
    {
        "id": UUID("00000000-0000-0000-0000-000000000004"),
        "email": "sarah@oipoint.dev",
        "name": "Sarah Traveler",
        "password": "demo12345",
        "role": "user",
    },
    {
        "id": UUID("00000000-0000-0000-0000-000000000005"),
        "email": "max@oipoint.dev",
        "name": "Max Backpacker",
        "password": "demo12345",
        "role": "user",
    },
]


# ----- threads (CA-focused) -----

THREADS: list[dict] = [
    {
        "title": "How do I get an e-visa for Uzbekistan in 2026?",
        "body": (
            "Planning a trip from Germany next month. Is the e-visa still 20 USD and "
            "approved within 3 days? Any gotchas with the new biometric photo rule?"
        ),
        "country": "Uzbekistan",
        "city": "Tashkent",
        "author": 3,
        "tags": ["visa", "e-visa", "uzbekistan"],
        "answers": [
            (1, "Yes — e-visa is still $20 USD, 3 business days. Photo must be 600×600.", True, 5),
            (2, "Make sure passport has 6 months validity. I got mine in 36 hours.", False, 2),
        ],
        "upvotes": 4,
    },
    {
        "title": "Bishkek to Karakol — marshrutka or shared taxi?",
        "body": (
            "Five hours either way. Looking for the most reliable option for a "
            "Friday afternoon departure with two backpacks."
        ),
        "country": "Kyrgyzstan",
        "city": "Bishkek",
        "author": 4,
        "tags": ["transport", "kyrgyzstan", "bishkek", "karakol"],
        "answers": [
            (
                2,
                "Shared taxi from Western Bus Station. ~700 KGS, 4-5h. Marshrutka is cheaper but stops constantly.",
                True,
                7,
            ),
        ],
        "upvotes": 6,
    },
    {
        "title": "Best plov in Samarkand?",
        "body": "Local recommendations only please — not a TripAdvisor list.",
        "country": "Uzbekistan",
        "city": "Samarkand",
        "author": 5,
        "tags": ["food", "uzbekistan", "samarkand"],
        "answers": [
            (3, "Osh Markazi at noon. Fridays are special — beef and yellow carrots only.", False, 4),
            (2, "Plov Center near Siab Bazaar. Always fresh, locals queue from 11.", True, 8),
        ],
        "upvotes": 5,
    },
    {
        "title": "Almaty in winter — is Shymbulak worth it for a beginner skier?",
        "body": "Two days, zero ski experience. Lessons in English available?",
        "country": "Kazakhstan",
        "city": "Almaty",
        "author": 3,
        "tags": ["kazakhstan", "almaty", "ski"],
        "answers": [
            (4, "Yes — beginner slope is great. Book lessons via Shymbulak app.", True, 3),
        ],
        "upvotes": 3,
    },
    {
        "title": "Crossing the Tajik–Kyrgyz border at Karamyk in 2026",
        "body": "Open for foreigners again? Heard it reopened in March.",
        "country": "Tajikistan",
        "city": None,
        "author": 5,
        "tags": ["tajikistan", "kyrgyzstan", "border", "pamir"],
        "answers": [
            (
                2,
                "Open since March 2026 for third-country nationals. Bring printed visa, no e-visa scan.",
                True,
                6,
            ),
        ],
        "upvotes": 4,
    },
    {
        "title": "Driving a rental from Bishkek to Song-Kul in June?",
        "body": "Sedan or 4x4? Two adults, no off-road experience.",
        "country": "Kyrgyzstan",
        "city": "Bishkek",
        "author": 4,
        "tags": ["kyrgyzstan", "transport", "song-kul", "rental"],
        "answers": [
            (3, "4x4. Sedans get stuck on the last 20km. Niva is plenty.", True, 5),
        ],
        "upvotes": 3,
    },
    {
        "title": "ATMs in Khorog — do international cards work?",
        "body": "Visa/MC. Going from Dushanbe in two weeks.",
        "country": "Tajikistan",
        "city": "Khorog",
        "author": 5,
        "tags": ["tajikistan", "khorog", "money", "atm"],
        "answers": [
            (
                2,
                "Amonatbonk ATM near central bazaar accepts Visa. Bring USD cash as backup.",
                True,
                3,
            ),
        ],
        "upvotes": 2,
    },
    {
        "title": "Is the Aral Sea trip from Nukus still doable?",
        "body": "Heard the road is rough. Worth it?",
        "country": "Uzbekistan",
        "city": "Nukus",
        "author": 4,
        "tags": ["uzbekistan", "aral-sea", "nukus"],
        "answers": [
            (3, "Yes — book a 4x4 tour from Ayimtour. Two days minimum.", False, 2),
            (2, "Worth it for the boats. Bring a respirator for dust.", True, 4),
        ],
        "upvotes": 5,
    },
    {
        "title": "Halal-friendly hostels in Astana?",
        "body": "Solo female traveler, looking for a women-only dorm.",
        "country": "Kazakhstan",
        "city": "Astana",
        "author": 3,
        "tags": ["kazakhstan", "astana", "hostel"],
        "answers": [
            (2, "Astana Backpackers has a 4-bed female dorm and a prayer room.", False, 1),
        ],
        "upvotes": 1,
    },
    {
        "title": "Best time to hike Ala Kul lake?",
        "body": "First-time trekker, average fitness. Three-day window.",
        "country": "Kyrgyzstan",
        "city": "Karakol",
        "author": 5,
        "tags": ["kyrgyzstan", "karakol", "trek", "ala-kul"],
        "answers": [
            (
                3,
                "Mid-July to mid-August. Earlier and the pass still has snow; later and it gets cold fast.",
                True,
                4,
            ),
        ],
        "upvotes": 3,
    },
    {
        "title": "Speaking Russian vs Uzbek in Tashkent",
        "body": "Should I learn Russian phrases or focus on Uzbek?",
        "country": "Uzbekistan",
        "city": "Tashkent",
        "author": 4,
        "tags": ["uzbekistan", "tashkent", "language"],
        "answers": [
            (3, "Russian gets you everywhere in Tashkent. Uzbek is great in regional cities.", True, 3),
        ],
        "upvotes": 2,
    },
    {
        "title": "Trains from Tashkent to Bukhara — Afrosiyob worth it?",
        "body": "Or take the slower Sharq?",
        "country": "Uzbekistan",
        "city": None,
        "author": 5,
        "tags": ["uzbekistan", "transport", "train"],
        "answers": [
            (2, "Afrosiyob — 3.5h, comfy. Sharq takes 6h. Pay the extra.", True, 4),
        ],
        "upvotes": 3,
    },
    {
        "title": "Photographing Charyn Canyon — best time of day?",
        "body": "Coming from Almaty for a day trip in May.",
        "country": "Kazakhstan",
        "city": None,
        "author": 4,
        "tags": ["kazakhstan", "photography", "charyn"],
        "answers": [
            (3, "Late afternoon. The walls light up red around 5pm.", False, 2),
        ],
        "upvotes": 2,
    },
    {
        "title": "Solo female safety in Dushanbe at night",
        "body": "Walking from Rudaki Park back to a hotel near Somoni Avenue.",
        "country": "Tajikistan",
        "city": "Dushanbe",
        "author": 4,
        "tags": ["tajikistan", "dushanbe", "safety"],
        "answers": [
            (
                2,
                "Generally safe, well-lit. Yandex Go is reliable if you'd rather not walk after 11pm.",
                True,
                3,
            ),
        ],
        "upvotes": 2,
    },
    {
        "title": "Connecting flights in Almaty vs Tashkent — which is smoother?",
        "body": "Schengen → final destination Dushanbe.",
        "country": None,
        "city": None,
        "author": 5,
        "tags": ["transport", "flights", "transit"],
        "answers": [
            (3, "Tashkent. Cleaner transit, better food court, English-speaking staff.", False, 1),
        ],
        "upvotes": 1,
    },
]


# ----- guide articles -----

GUIDES: list[dict] = [
    {
        "country": "Kyrgyzstan",
        "city": "Bishkek",
        "category": "visa",
        "title": "Kyrgyzstan visa-free entry — full list (2026)",
        "content": (
            "Citizens of 60+ countries (EU, UK, US, Japan, Canada, Australia, Korea, "
            "and more) enjoy 60 days visa-free. Bring a passport with 6+ months validity. "
            "Overstaying triggers a fine of 10,000 KGS at the airport — pay in cash on departure."
        ),
        "author": 1,
    },
    {
        "country": "Uzbekistan",
        "city": None,
        "category": "visa",
        "title": "Uzbekistan e-visa step-by-step",
        "content": (
            "Apply at e-visa.gov.uz. Cost: $20 USD. Processing: 3 working days. "
            "Photo specs: 600×600 px, white background, no glasses. Approval arrives by email; "
            "print two copies before flying."
        ),
        "author": 1,
    },
    {
        "country": "Kyrgyzstan",
        "city": "Bishkek",
        "category": "transport",
        "title": "Marshrutkas vs taxis in Bishkek",
        "content": (
            "Marshrutkas (15 KGS) are the cheapest option but rarely have English signs. "
            "Yandex Go and Namba Taxi work reliably; expect 80–250 KGS for cross-city trips. "
            "Avoid hailing unmarked cars at night."
        ),
        "author": 1,
    },
    {
        "country": "Uzbekistan",
        "city": None,
        "category": "transport",
        "title": "High-speed Afrosiyob train guide",
        "content": (
            "Tashkent → Samarkand → Bukhara → Khiva. Buy tickets via railway.uz at least 3 days "
            "ahead. Business class is worth $5 extra for the upgraded seats and meals. "
            "Bring your passport — every ticket is name-locked."
        ),
        "author": 1,
    },
    {
        "country": "Kazakhstan",
        "city": "Almaty",
        "category": "food",
        "title": "Almaty street food essentials",
        "content": (
            "Try shashlyk at Green Bazaar, lagman at any 'Уйгур' restaurant, and beshbarmak at "
            "Kishlak. Tap water is potable; locals still prefer bottled. Tipping 10% in "
            "sit-down restaurants is appreciated."
        ),
        "author": 1,
    },
    {
        "country": "Tajikistan",
        "city": "Dushanbe",
        "category": "safety",
        "title": "Dushanbe traveler safety basics",
        "content": (
            "Dushanbe is one of the safest capitals in the region. Standard precautions apply: "
            "avoid carrying large amounts of cash, use registered taxis after midnight, and "
            "be aware that photographing government buildings is restricted."
        ),
        "author": 1,
    },
    {
        "country": "Kyrgyzstan",
        "city": None,
        "category": "routes",
        "title": "Classic two-week Kyrgyzstan loop",
        "content": (
            "Bishkek → Burana Tower → Kochkor → Song-Kul (yurt camp) → Naryn → Tash Rabat → "
            "Karakol → Jeti-Oguz → Cholpon-Ata → Bishkek. Hire a 4x4 with driver from Bishkek; "
            "expect 1500–1800 USD all-in for two travelers."
        ),
        "author": 1,
    },
    {
        "country": "Uzbekistan",
        "city": "Samarkand",
        "category": "routes",
        "title": "One-day walking route through Samarkand",
        "content": (
            "Start at Registan early. Walk to Bibi-Khanym Mosque, then Siab Bazaar for lunch. "
            "Afternoon: Shah-i-Zinda necropolis, finish at Gur-e-Amir at sunset. "
            "All within 2km of each other; comfortable shoes essential."
        ),
        "author": 1,
    },
]


# ----- catalog businesses -----

BUSINESSES: list[dict] = [
    {
        "catalog_kind": "service",
        "type": "tour_guide",
        "name": "Pamir Trails — Local Guide Cooperative",
        "description": (
            "Family-run guiding service operating since 2014 across the Pamir Highway. "
            "Permits, transport, and homestay logistics handled in one package. "
            "English, Russian, French."
        ),
        "country": "tj",
        "city": "Khorog",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 5, "Saved our trip. Got us through the Wakhan in two days flat."), (3, 5, "Top-notch logistics. Worth every som.")],
    },
    {
        "catalog_kind": "service",
        "type": "accommodation",
        "name": "Tash Rabat Yurt Camp",
        "description": (
            "Six traditional yurts at 3,200m altitude, 800m from the Tash Rabat caravanserai. "
            "Hot meals, pit toilets, no electricity after 10pm. Open May–October."
        ),
        "country": "kg",
        "city": "Naryn",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 4, "Magical sunset. Bring a sleeping liner — bedding is OK but basic.")],
    },
    {
        "catalog_kind": "place",
        "type": "cafe",
        "name": "Café Cosmonaut",
        "description": (
            "Soviet-themed cafe with strong filter coffee, real cheesecake, and reliable Wi-Fi "
            "(passcode at the counter). A favorite remote-work spot in central Bishkek."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": True,
        "creator": 3,
        "reviews": [(4, 5, "Best flat white in Bishkek. The chef knows what 'medium rare' means."), (5, 4, "Wi-Fi gets shaky after 8pm but coffee is excellent.")],
    },
    {
        "catalog_kind": "service",
        "type": "car_rental",
        "name": "Tashkent Loft 17",
        "description": (
            "Two-bedroom apartment near Mustaqillik Maydoni with full kitchen, washing "
            "machine, and 200Mbps fiber. 4-night minimum stay."
        ),
        "country": "uz",
        "city": "Tashkent",
        "verified": False,
        "creator": 3,
        "reviews": [],
    },
    {
        "catalog_kind": "service",
        "type": "tour_guide",
        "name": "Almaty Mountain Guides",
        "description": (
            "Licensed alpine guides for Big Almaty Lake, Tuyuk-Su, and beginner ice climbing. "
            "All guides are certified by the Kazakhstan Mountain Federation."
        ),
        "country": "kz",
        "city": "Almaty",
        "verified": True,
        "creator": 2,
        "reviews": [(5, 5, "Pro-level safety briefing. Felt secure on every step.")],
    },
    {
        "catalog_kind": "service",
        "type": "accommodation",
        "name": "Hotel Asaka",
        "description": (
            "Mid-range city hotel in Bukhara's old town. 22 rooms, breakfast included, "
            "rooftop with views of Kalon Minaret. English-speaking front desk."
        ),
        "country": "uz",
        "city": "Bukhara",
        "verified": True,
        "creator": 3,
        "reviews": [(4, 4, "Great location, thin walls. Ask for a room not facing the courtyard.")],
    },
    {
        "catalog_kind": "place",
        "type": "cafe",
        "name": "Merci Bakery",
        "description": (
            "Family bakery serving fresh non, samsa, and home-made jams. "
            "Open 7am–8pm. Cash and Visa accepted."
        ),
        "country": "uz",
        "city": "Samarkand",
        "verified": False,
        "creator": 5,
        "reviews": [],
    },
    {
        "catalog_kind": "service",
        "type": "tour_firm",
        "name": "Karakol Treks",
        "description": (
            "Multi-day trekking outfitter focused on Ala-Kul, Ala-Archa, and Jyrgalan. "
            "Provides porters, food, tents, and CBT-registered drivers from Bishkek."
        ),
        "country": "kg",
        "city": "Karakol",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 5, "Five-day Ala-Kul circuit was world-class. Book 2 weeks ahead.")],
    },
    {
        "catalog_kind": "service",
        "type": "accommodation",
        "name": "Astana City Suites",
        "description": (
            "Studio rentals near Bayterek Tower. 24/7 reception, gym, secure parking. "
            "Long-stay discounts for 7+ nights."
        ),
        "country": "kz",
        "city": "Astana",
        "verified": False,
        "creator": 3,
        "reviews": [],
    },
    {
        "catalog_kind": "service",
        "type": "accommodation",
        "name": "Pamir Lodge",
        "description": (
            "Backpacker-friendly lodge with shared kitchen, garden, and jeep-tour booking desk. "
            "Wi-Fi works only in the courtyard. 2-min walk to the bazaar."
        ),
        "country": "tj",
        "city": "Khorog",
        "verified": True,
        "creator": 2,
        "reviews": [(5, 4, "Perfect base for Pamir Highway. Owner Karim is a goldmine of info.")],
    },
    # --- Kyrgyzstan demo: Places ---
    {
        "catalog_kind": "place",
        "type": "natural_location",
        "name": "Son-Kul Lake",
        "description": (
            "High-altitude alpine lake at ~3,016m. Best visited June–September. "
            "Expect cold nights even in summer; sunsets are unreal."
        ),
        "country": "kg",
        "city": "Naryn",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 5, "Incredible place. Bring layers and a headlamp."), (5, 5, "One of the most beautiful nights under the stars.")],
    },
    {
        "catalog_kind": "place",
        "type": "natural_location",
        "name": "Ala-Archa National Park",
        "description": (
            "Easy day trip from Bishkek for hikes and mountain views. "
            "Great trails for beginners and strong trekkers alike."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": True,
        "creator": 3,
        "reviews": [(4, 5, "Perfect first hike in Kyrgyzstan. Go early to beat crowds.")],
    },
    {
        "catalog_kind": "place",
        "type": "landmark",
        "name": "Osh Bazaar",
        "description": (
            "Bishkek's biggest market. Spices, dried fruit, felt hats, and the best people-watching. "
            "Bring small cash and keep your phone secure in crowds."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": False,
        "creator": 5,
        "reviews": [(4, 4, "Busy but worth it. Amazing samsa near the entrance.")],
    },
    {
        "catalog_kind": "place",
        "type": "cafe",
        "name": "Sierra Coffee Bishkek",
        "description": (
            "Specialty coffee with reliable Wi‑Fi and a quiet upstairs seating area. "
            "Good spot to plan routes and meet other travelers."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 5, "Great espresso and friendly baristas.")],
    },
    {
        "catalog_kind": "place",
        "type": "restaurant",
        "name": "Navat Restaurant",
        "description": (
            "Classic Kyrgyz/Central Asian dishes in a beautiful interior. "
            "Try lagman, manty, and the house tea set."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": True,
        "creator": 4,
        "reviews": [(5, 4, "Touristy but consistently good food."), (3, 5, "Excellent manty and service.")],
    },
    # --- Kyrgyzstan demo: Services ---
    {
        "catalog_kind": "service",
        "type": "yurt_stay",
        "name": "Song-Kul Yurt Camp",
        "description": (
            "Family-run yurt stay near Son‑Kul with meals included. "
            "Horse rides available; best for 1–2 nights to acclimatize."
        ),
        "country": "kg",
        "city": "Naryn",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 5, "Warm hosts and amazing food. Nights are freezing—bring a liner.")],
    },
    {
        "catalog_kind": "service",
        "type": "tour_guide",
        "name": "Karakol Local Guide",
        "description": (
            "English/Russian-speaking local guide for Ala‑Kul and Jeti‑Oguz routes. "
            "Helps with permits, transport, and meal planning."
        ),
        "country": "kg",
        "city": "Karakol",
        "verified": True,
        "creator": 3,
        "reviews": [(4, 5, "Solid pacing and great local knowledge."), (5, 4, "Good communication and safe decisions in bad weather.")],
    },
    {
        "catalog_kind": "service",
        "type": "car_rental",
        "name": "Bishkek 4x4 Car Rental",
        "description": (
            "Self-drive 4x4 rentals for Song‑Kul and Issyk‑Kul loops. "
            "Includes basic recovery gear and offline maps."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": False,
        "creator": 4,
        "reviews": [(4, 4, "Car was reliable. Make sure to take photos before pickup.")],
    },
    {
        "catalog_kind": "service",
        "type": "experience",
        "name": "Horse Trekking Song-Kul",
        "description": (
            "Guided horse trek to the lakeside and nearby viewpoints. "
            "Beginner-friendly horses; helmets available on request."
        ),
        "country": "kg",
        "city": "Naryn",
        "verified": True,
        "creator": 2,
        "reviews": [(4, 5, "Highlight of our trip. Sunrise ride was unforgettable.")],
    },
    {
        "catalog_kind": "service",
        "type": "tour",
        "name": "Issyk-Kul Day Tour",
        "description": (
            "Day tour from Bishkek to Issyk‑Kul with stops at Burana Tower and a lakeside lunch. "
            "Private and small-group options."
        ),
        "country": "kg",
        "city": "Bishkek",
        "verified": True,
        "creator": 3,
        "reviews": [(4, 5, "Well-paced itinerary and comfortable transport."), (5, 4, "Great guide; lunch stop was a bit rushed.")],
    },
]


def _get_or_create_user(session, payload: dict) -> UserModel:
    existing = session.scalar(select(UserModel).where(UserModel.id == payload["id"]))
    if existing:
        return existing
    user = UserModel(
        id=payload["id"],
        email=payload["email"].lower(),
        name=payload["name"],
        password_hash=hash_password(payload["password"]),
        role=payload["role"],
    )
    session.add(user)
    session.flush()
    return user


def _ensure_badge_catalogue(session) -> None:
    existing = {b.code for b in session.scalars(select(BadgeModel)).all()}
    for code, label, description, threshold in BADGE_CATALOGUE:
        if code in existing:
            continue
        session.add(
            BadgeModel(code=code, label=label, description=description, threshold=threshold)
        )


def _ensure_tag(session, slug: str) -> TagModel:
    m = session.scalar(select(TagModel).where(TagModel.slug == slug))
    if m:
        return m
    m = TagModel(slug=slug, label=slug.replace("-", " ").title())
    session.add(m)
    session.flush()
    return m


def _seed_threads(session, users: list[UserModel]) -> None:
    if session.scalar(select(ThreadModel.id).limit(1)):
        return
    for spec in THREADS:
        author = users[spec["author"] - 1]
        thread = ThreadModel(
            id=uuid4(),
            title=spec["title"],
            body=spec["body"],
            country=spec.get("country"),
            city=spec.get("city"),
            author_id=author.id,
            created_at=datetime.now(UTC),
        )
        session.add(thread)
        session.flush()
        for slug in spec.get("tags", []):
            tag = _ensure_tag(session, slug)
            session.add(ThreadTagModel(thread_id=thread.id, tag_id=tag.id))
        # vote weights — pick distinct voters, skip the author
        upvotes = spec.get("upvotes", 0)
        voters = [u for u in users if u.id != author.id][:upvotes]
        for voter in voters:
            session.add(
                VoteModel(
                    user_id=voter.id,
                    target_type="thread",
                    target_id=thread.id,
                    value=1,
                )
            )
        for ans_idx, (author_idx, body, accepted, ans_upvotes) in enumerate(spec.get("answers", [])):
            ans_author = users[author_idx - 1]
            answer = AnswerModel(
                id=uuid4(),
                thread_id=thread.id,
                author_id=ans_author.id,
                body=body,
                is_accepted=accepted,
            )
            session.add(answer)
            session.flush()
            ans_voters = [u for u in users if u.id != ans_author.id][:ans_upvotes]
            for voter in ans_voters:
                session.add(
                    VoteModel(
                        user_id=voter.id,
                        target_type="answer",
                        target_id=answer.id,
                        value=1,
                    )
                )


def _seed_guides(session, users: list[UserModel]) -> None:
    if session.scalar(select(GuideArticleModel.id).limit(1)):
        return
    for spec in GUIDES:
        session.add(
            GuideArticleModel(
                id=uuid4(),
                country=spec["country"],
                city=spec.get("city"),
                category=spec["category"],
                title=spec["title"],
                content=spec["content"],
                author_id=users[spec["author"] - 1].id,
            )
        )


def _seed_businesses(session, users: list[UserModel]) -> None:
    if session.scalar(select(BusinessModel.id).limit(1)):
        return
    for spec in BUSINESSES:
        creator = users[spec["creator"] - 1]
        owner_id = None if spec.get("catalog_kind") == "place" else creator.id
        business = BusinessModel(
            id=uuid4(),
            catalog_kind=spec.get("catalog_kind") or "service",
            type=spec["type"],
            name=spec["name"],
            description=spec["description"],
            country=spec["country"],
            city=spec.get("city"),
            address=spec.get("address"),
            latitude=spec.get("latitude"),
            longitude=spec.get("longitude"),
            verified=spec["verified"],
            created_by=owner_id,
        )
        session.add(business)
        session.flush()
        for reviewer_idx, rating, content in spec.get("reviews", []):
            reviewer = users[reviewer_idx - 1]
            if reviewer.id == creator.id:
                continue
            session.add(
                ReviewModel(
                    id=uuid4(),
                    business_id=business.id,
                    user_id=reviewer.id,
                    rating=rating,
                    content=content,
                )
            )


def _refresh_search_vectors(session) -> None:
    for stmt in (
        text(
            "UPDATE threads SET search_vector = "
            "setweight(to_tsvector('english', coalesce(title, '')), 'A') || "
            "setweight(to_tsvector('english', coalesce(body, '')), 'B')"
        ),
        text(
            "UPDATE guide_articles SET search_vector = "
            "setweight(to_tsvector('english', coalesce(title, '')), 'A') || "
            "setweight(to_tsvector('english', coalesce(content, '')), 'B')"
        ),
        text(
            "UPDATE businesses SET search_vector = "
            "setweight(to_tsvector('english', coalesce(name, '')), 'A') || "
            "setweight(to_tsvector('english', coalesce(description, '')), 'B') || "
            "setweight(to_tsvector('english', coalesce(address, '')), 'C')"
        ),
    ):
        session.execute(stmt)


def main() -> None:
    with SessionLocal() as session:
        _ensure_badge_catalogue(session)
        users = [_get_or_create_user(session, payload) for payload in USERS]
        _seed_threads(session, users)
        _seed_guides(session, users)
        _seed_businesses(session, users)
        _refresh_search_vectors(session)
        session.commit()

        repo = ReputationRepository(session)
        for u in users:
            recalc_user_reputation(repo=repo, user_id=u.id)
        session.commit()

    print(
        "Seed complete. Admin login: admin@oipoint.dev / admin12345"
        " — demo users: nurlan|dilnoza|sarah|max @oipoint.dev / demo12345"
    )


if __name__ == "__main__":
    main()
