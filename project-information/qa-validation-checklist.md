# Codex QA Validation Checklist

This checklist implements `prompts/codex.md` as a repeatable validation process for OiPoint.

## Role

Codex validates Cursor changes. Codex should test, review, challenge, and protect scope. It should not rebuild the project, rewrite architecture, or add large features unless explicitly requested.

## Product Guardrails

OiPoint must remain a trusted travel intelligence platform.

Reject or challenge changes that turn the product into:

- CRM
- Booking platform
- Payment system
- Generic social feed
- Fake AI chatbot

## Architecture Guardrails

- DDD boundaries remain clear.
- Business logic stays out of API routes where practical.
- Guides are Users with a guide role/profile.
- Businesses are owned by Users.
- No duplicate auth/account systems.
- Small surgical fixes only.

## Standard Validation Steps

1. Run backend tests.
2. Run frontend typecheck.
3. Run frontend tests.
4. Check Docker Compose config when setup/runtime files change.
5. Review changed areas for DDD boundary violations.
6. Check whether product scope drift was introduced.
7. For demo-related changes, validate the demo flow against seeded or sourced data.

## Demo Flow To Validate

Prompt: `3 days in Issyk-Kul with local guide`

Expected checks:

- Trip planner works.
- Related forum threads appear.
- Local guides appear.
- Catalog places appear.
- Trust signals appear.
- No hallucinated data.
- Sources or references are shown.

Current status: the MVP has forum, guide articles, local guide profiles, catalog, trust signals, and search. It does not currently have a dedicated trip planner, so this demo flow cannot fully pass without a product decision.

## Required Review Output

Use this format for QA reports:

```md
## Summary
What changed and current status.

## Critical Issues
Blocking bugs.

## Product Risks
Scope creep or wrong direction.

## Architecture Issues
DDD/modeling problems.

## Tests
What passed, failed, or should be added.

## Suggested Fixes
Small surgical fixes only.

## Verdict
PASS / PASS WITH MINOR ISSUES / FAIL
```
