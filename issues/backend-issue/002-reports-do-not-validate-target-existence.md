# Reports can reference non-existent targets

## Area

Backend: `oipoint-backend/app/modules/moderation`.

## Severity

Medium.

## What happens

`POST /api/v1/reports` accepts a `target_type` and `target_id`, but `file_report` only validates the reason length. It does not verify that the target thread, answer, review, or business actually exists.

Relevant code:

- `oipoint-backend/app/modules/moderation/application/use_cases.py`
- `oipoint-backend/app/modules/moderation/api/routes.py`

## Why it matters

Admins can receive reports for content that never existed or was already deleted. That weakens moderation quality and can confuse the admin queue.

## Suggested fix

Add a target existence check in the moderation application/API layer while keeping DDD boundaries clean. Options:

- Add a small target lookup service that calls the owning repositories.
- Or add explicit validation in the API route before calling `file_report`.

Return `404` for missing targets and add tests for each target type.
