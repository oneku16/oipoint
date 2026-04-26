# Current QA Review

## Summary

Implemented the updated Codex role from `prompts/codex.md` as a QA/validation operating mode. Current codebase includes the original MVP plus newer local guide profile functionality. The core test suites pass.

## Critical Issues

None found in the executed automated checks.

## Product Risks

The requested demo flow, `3 days in Issyk-Kul with local guide`, expects a trip planner. The current MVP does not include a dedicated trip planner. Building one would be a larger feature and should not be added under the QA role without explicit product approval.

## Architecture Issues

No blocking DDD violation found in the current validation pass. The guide-profile implementation follows the prompt rule that guides are Users with guide role/profile rather than a separate account system.

Areas to keep watching:

- Keep guide profile business rules in the guides application layer, not the API route.
- Keep catalog businesses owned by Users.
- Avoid adding booking/payment logic into guides or catalog.

## Tests

Passed:

- Backend: `uv run pytest` — 29 passed.
- Frontend: `npm run typecheck` — passed.
- Frontend: `npm test` — 6 passed.

Noted warning:

- Frontend review-form test emits React `act(...)` warnings from `AuthProvider`. Tests still pass, but the warning should be cleaned up when touching that test/provider again.

## Suggested Fixes

- Treat trip planner as a product decision, not a QA patch.
- If the demo flow is required, define a small MVP version first: search-based itinerary results with cited internal sources, not generated/hallucinated content.
- Add a dedicated demo-flow validation test only after the expected planner behavior is defined.

## Verdict

PASS WITH MINOR ISSUES
