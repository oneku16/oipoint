# Auth tokens are stored in localStorage

## Area

Frontend: `oipoint-frontend/lib/api.ts` and `oipoint-frontend/components/auth-provider.tsx`.

## Severity

Medium for production, acceptable only as MVP tradeoff.

## What happens

Access and refresh tokens are stored in `window.localStorage`.

Relevant code:

- `oipoint-frontend/lib/api.ts`
- `oipoint-frontend/components/auth-provider.tsx`

## Why it matters

Any future XSS bug can read both tokens. Because the refresh token is also present, an attacker can keep a session alive until refresh-family reuse protection or logout intervenes.

## Suggested fix

Move refresh tokens to `HttpOnly`, `Secure`, `SameSite=Lax` cookies. Keep access tokens short lived. Consider a backend session refresh endpoint that reads the cookie and returns only a new access token.

At minimum, document this as an MVP-only security tradeoff before deploying publicly.
