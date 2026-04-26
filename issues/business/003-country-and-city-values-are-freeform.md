# Country and city values are freeform strings

## Area

Business logic: taxonomy and filtering.

## Severity

Low now, medium as content grows.

## What happens

The frontend mostly presents known countries, but backend APIs accept freeform `country` and `city` strings for threads and businesses. Filters use exact string matching.

Relevant code:

- `oipoint-backend/app/modules/forum/api/schemas.py`
- `oipoint-backend/app/modules/catalog/api/schemas.py`
- `oipoint-backend/app/modules/forum/infra/repository.py`
- `oipoint-backend/app/modules/catalog/infra/repository.py`

## Why it matters

Small differences like `Kyrgyzstan`, `Kyrgyz Republic`, `kyrgyzstan`, or misspellings can fragment browse pages, search facets, and analytics.

## Product decision needed

Decide whether OiPoint stores:

- Display names only.
- ISO country codes plus display labels.
- A dedicated location taxonomy table.

Recommended MVP fix: store canonical country codes in APIs and map them to labels in the frontend.
