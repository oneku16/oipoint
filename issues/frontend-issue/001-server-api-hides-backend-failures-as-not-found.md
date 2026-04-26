# Server fetch helper can hide backend failures as 404 pages

## Area

Frontend: `oipoint-frontend/lib/server-api.ts` and server-rendered pages.

## Severity

Medium.

## What happens

`serverApiGet` returns `null` for any failed fetch, non-OK response, or response envelope error. Detail pages treat `null` as `notFound()`.

Relevant code:

- `oipoint-frontend/lib/server-api.ts`
- `oipoint-frontend/app/threads/[id]/page.tsx`
- `oipoint-frontend/app/catalog/[id]/page.tsx`

## Why it matters

If the backend is down, misconfigured, or returns a 500, users see a 404-style page instead of a real service error. That makes production issues harder to detect and hides failures.

## Suggested fix

Preserve status information in `serverApiGet`.

Possible shape:

```ts
type ServerApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; status: number; message: string };
```

Use `notFound()` only for true backend `404`; render or throw for `500`, network errors, and configuration errors.
