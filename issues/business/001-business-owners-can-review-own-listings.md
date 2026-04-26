# Business owners can review their own listings

## Area

Business logic: catalog reviews.

## Severity

Medium.

## What happens

The backend prevents duplicate reviews per user/business, but does not prevent the listing creator from reviewing their own business.

Relevant code:

- `oipoint-backend/app/modules/catalog/application/use_cases.py`
- `oipoint-backend/app/modules/catalog/infra/repository.py`

## Why it matters

Self-reviews can inflate ratings and weaken trust. OiPoint depends on credible local recommendations, so review integrity matters even in the MVP.

## Product decision needed

Decide one:

- Block owners from reviewing their own listings.
- Allow owner replies, but not star ratings.
- Allow self-reviews but label them clearly as owner-authored.

Recommended MVP fix: block self-reviews with a `400` or `409` response and add a backend test.
