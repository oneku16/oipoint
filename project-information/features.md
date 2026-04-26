# OiPoint Site Features

OiPoint is a web-first travel intelligence platform for Central Asia. It combines a community Q&A forum, practical country guides, trusted business catalog, reputation system, unified search, and admin moderation.

## 1. Public Home / Community Feed

- Opens to the latest community forum threads.
- Shows real traveler questions and answers.
- Supports country filtering.
- Supports tag and search-query filtering through URL parameters.
- Shows thread metadata:
  - Country
  - City
  - Tags
  - Vote count
  - Answer count
  - Accepted-answer status
  - Created date
- Provides a clear entry point to ask a new question.

## 2. Authentication

- User registration with email, name, and password.
- User login with email and password.
- JWT access token and refresh token flow.
- Automatic token refresh on authenticated frontend requests.
- Logout support.
- Auth-aware navigation and protected pages.
- Demo seeded accounts for admin and users.

## 3. Forum / Questions

- Browse all threads.
- Filter threads by:
  - Country
  - City
  - Tag
  - Text query
- Open a thread detail page.
- Create a new thread as an authenticated user.
- Add title, body, country, city, and tags.
- Auto-tagging background task for new threads.
- Upvote or downvote threads.
- Prevent self-voting on own content.
- Show answer count and accepted-answer status.

## 4. Answers

- Authenticated users can answer a thread.
- Answers appear on the thread detail page.
- Users can upvote or downvote answers.
- Thread author can accept an answer.
- Accepted answers are visually marked.
- Accepted answers contribute to reputation.

## 5. Country Guides

- Browse guide articles across countries.
- Open country-specific guide pages.
- Guide articles are grouped by practical travel categories:
  - Visa
  - Transport
  - Food
  - Safety
  - Routes
- Filter guide articles by category.
- Show article country, city, category, title, content, and last-updated date.
- Seed data includes practical Central Asia guide content.

## 6. Business Catalog

- **Places vs services:** The catalog distinguishes **places** (community-suggested discovery points such as cafés or landmarks) from **services** (provider-owned listings such as tour guides or accommodations). Clients must send `catalog_kind` (`place` or `service`) when creating a listing; the API does not infer it from `type` alone.
- **`created_by` semantics:** For **places**, `created_by` identifies the user who suggested or submitted the entry; they do not imply ownership of the real-world location. For **services**, `created_by` identifies the user who created the listing and acts as the provider/owner of that supply listing until a dedicated owner field exists. **Admin verification** (`verified`) is separate from who created the row; new listings are unverified by default.
- Browse businesses and local services.
- Supported business types:
  - Guides
  - Hotels
  - Cafés
  - Rentals
- Filter catalog by:
  - Country
  - Business type
  - Verified-only status
- Open a business profile/detail page.
- Show business details:
  - Name
  - Type
  - Description
  - Country
  - City
  - Verification badge
  - Average rating
  - Review count
- Authenticated users can create business listings through the backend API.

## 7. Local Guide Profiles

- Users can create guide profiles under their existing OiPoint account.
- Creating a guide profile promotes the user role to `guide`.
- Guide profiles include:
  - Base country
  - Cities
  - Languages
  - Bio
  - Public contact links
- Public guide directory is available at `/guides`.
- Public guide detail pages are available at `/guides/[id]`.
- Guide cards show trust signals:
  - Verified guide badge
  - Trusted status
  - Reputation score
- Admins can verify and unverify guide profiles through backend admin endpoints.
- This keeps guides as Users, not as a separate account/auth system.

## 8. Reviews and Ratings

- Authenticated users can leave reviews on business profiles.
- Reviews include:
  - 1-5 star rating
  - Text content
  - Reviewer profile link
  - Created date
- Backend enforces one review per user per business.
- Business profile calculates average rating and total review count.

## 9. Unified Search

- Search page queries across multiple content types.
- Search scopes:
  - All
  - Threads
  - Guides
  - Catalog
- Backend uses PostgreSQL full-text search.
- Search results include:
  - Result type
  - Title
  - Snippet
  - Country
  - City
  - Score
- Result links route to the relevant page:
  - Thread detail
  - Business detail
  - Guide area
- Search provider is abstracted so a future LLM or embeddings provider can be added later.

## 10. User Profiles and Reputation

- Public user profile pages.
- Profile shows:
  - Name
  - Role
  - Reputation score
  - Created date
  - Badges
  - Contribution stats
- Contribution stats include:
  - Threads
  - Answers
  - Reviews
  - Accepted answers
- Reputation recalculation runs from backend use cases/background tasks.
- Badge catalogue exists for reputation milestones.

## 11. Trust Signals

- Verified businesses show a verification badge.
- Verified guide profiles show a verified guide badge.
- Accepted answers show an accepted-answer badge.
- User reputation and badges help identify trusted contributors.
- Admin verification supports catalog trust.

## 12. Moderation and Admin

- Admin-only dashboard at `/admin`.
- Admins can view open reports.
- Admins can resolve or dismiss reports.
- Admins can delete reported threads.
- Admins can directly delete threads by UUID.
- Admins can directly delete answers by UUID.
- Admins can verify or unverify businesses.
- Admins can verify or unverify guide profiles.
- Regular users are blocked from admin endpoints.

## 13. Reporting

- Authenticated users can report content through the backend API.
- Supported report targets:
  - Thread
  - Answer
  - Review
  - Business
- Reports include reason, reporter, target, status, and resolution metadata.
- Admin queue lists open reports.

## 14. Backend API

- REST API under `/api/v1`.
- Consistent response envelope:
  - `data`
  - `error`
- FastAPI OpenAPI documentation available.
- Health endpoint at `/health`.
- Main API areas:
  - Auth
  - Threads
  - Answers
  - Guide
  - Guides
  - Catalog
  - Reviews
  - Profiles
  - Badges
  - Search
  - Reports
  - Admin

## 15. Background Jobs

- Celery worker runs alongside the API.
- Redis is used as broker/backend.
- Background tasks include:
  - Auto-tag new threads
  - Recalculate reputation
  - Reindex search vectors
  - Reindex all searchable content

## 16. Data and Local Demo

- PostgreSQL stores application data.
- Alembic migrations create the schema.
- Seed script loads demo users and Central Asia content.
- Seed data is idempotent.
- Demo accounts include admin and regular users.
- Docker Compose starts the full local MVP stack.

## 17. Testing and Quality

- Backend pytest coverage for:
  - Auth flows
  - Forum flows
  - Catalog flows
  - Guide profile flows
  - Moderation flows
  - Guide/search MVP flows
- Frontend Vitest tests for utility/component behavior.
- TypeScript typecheck for frontend.
- Docker Compose build and startup path verified.

## 18. Current MVP Limitations / Future Features

- No image uploads yet.
- No trip planner yet.
- No live map yet.
- No chat yet.
- No booking or escrow yet.
- No payments or ads yet.
- No email verification or password reset email flow yet.
- Search is PostgreSQL FTS, not LLM-backed yet.
- Mobile app is not included in the MVP.
