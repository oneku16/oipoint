# Orphaned answer votes after deleting a thread

## Area

Backend: `oipoint-backend/app/modules/forum` and `oipoint-backend/app/modules/moderation`.

## Severity

Medium.

## What happens

`DELETE /api/v1/admin/threads/{thread_id}` removes votes for the thread target, then deletes the thread. Answers are deleted by cascade, but votes for those answers are not tied to answers by a foreign key because `votes.target_id` is polymorphic.

Relevant code:

- `oipoint-backend/app/modules/moderation/api/routes.py`
- `oipoint-backend/app/modules/forum/infra/models.py`

## Why it matters

Deleted answers can leave orphaned `votes` rows with `target_type = 'answer'`. This can pollute future reputation calculations or admin/debug queries.

## Suggested fix

Before deleting a thread, collect its answer IDs and delete votes where:

- `target_type = 'answer'`
- `target_id IN (<answer ids>)`

Add a backend test that creates a thread, answer, answer vote, deletes the thread as admin, and asserts no orphan answer votes remain.
