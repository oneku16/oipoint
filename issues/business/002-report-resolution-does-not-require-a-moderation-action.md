# Reports can be resolved without an explicit moderation action

## Area

Business logic: moderation workflow.

## Severity

Low to medium.

## What happens

Admins can mark a report as `resolved` or `dismissed`. The backend does not require or record what action was taken beyond the status. Deleting content is a separate endpoint/action.

Relevant code:

- `oipoint-backend/app/modules/moderation/application/use_cases.py`
- `oipoint-backend/app/modules/moderation/api/routes.py`
- `oipoint-frontend/app/admin/page.tsx`

## Why it matters

For a real community product, moderation history needs an audit trail: why a report was resolved, whether content was removed, and who made the decision.

## Product decision needed

Define moderation outcomes, for example:

- `dismissed_no_violation`
- `content_removed`
- `content_kept_warning_sent`
- `duplicate_report`

Then store resolution notes/action metadata and expose it in the admin UI.
