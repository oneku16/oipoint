# Demo flow expects a trip planner, but the MVP does not define one

## Area

Business logic and product scope.

## Severity

Medium if the demo is required soon.

## What happens

The updated Codex QA prompt asks validation for this demo flow:

`3 days in Issyk-Kul with local guide`

It expects:

- Trip planner works
- Related forum threads appear
- Guides appear
- Catalog places appear
- Trust signals appear
- No hallucinated data
- Sources/references are shown

The current MVP has forum threads, guides, catalog, trust signals, and search. It does not have a dedicated trip-planner feature.

## Why it matters

Without a defined trip planner, this demo flow cannot fully pass. Adding a planner casually could create scope creep into an AI chatbot, booking platform, or hallucinated itinerary generator, which the Codex prompt explicitly rejects.

## Product decision needed

Decide whether the MVP should include a small trip-planning feature.

Recommended MVP-safe version:

- Search-based trip plan page for a query.
- Uses only existing OiPoint data: guide articles, forum threads, guide profiles, and catalog businesses.
- Shows source cards/references for every recommendation.
- Does not invent facts or availability.
- Does not include booking, payment, or chat.

## Suggested next step

Write a short product spec before implementation. Then add backend/frontend tests for the demo query.
