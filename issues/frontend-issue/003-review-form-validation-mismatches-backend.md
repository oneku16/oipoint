# Review form allows text the backend rejects

## Area

Frontend: `oipoint-frontend/app/catalog/[id]/business-detail-view.tsx`.

## Severity

Low.

## What happens

The review form uses `minLength={5}`, but the backend requires review content to be at least 10 characters.

Relevant code:

- Frontend: `oipoint-frontend/app/catalog/[id]/business-detail-view.tsx`
- Backend: `oipoint-backend/app/modules/catalog/application/use_cases.py`

## Why it matters

Users can submit a review that passes browser validation but is rejected by the API. The error is shown as a toast, but this still feels broken.

## Suggested fix

Change the frontend review textarea to `minLength={10}` and disable submit until trimmed content has at least 10 characters.

Add a small component test or e2e smoke test for review form validation.
