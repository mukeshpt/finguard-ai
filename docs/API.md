# FinGuard AI — REST API Reference

Base URL: `http://localhost:8000/api` (interactive OpenAPI docs at `http://localhost:8000/docs`)

## Authentication
- `POST /api/auth/register` — Register user, returns Bearer JWT + user profile.
- `POST /api/auth/login` — Authenticate with email/password, returns Bearer JWT.
- `POST /api/auth/demo-login` — 1-click sign-in as clearly labeled Demo Analyst (`demo@finguard.ai`).
- `POST /api/auth/logout` — Revokes active JWT session server-side.
- `GET /api/auth/me` — Fetch current authenticated profile.
- `PATCH /api/auth/profile` — Update name and preferred AI provider mode.

## Investigations
- `POST /api/investigations/analyze` — Analyze `text`, `url`, or `video` claim (Authenticated).
- `POST /api/investigations/analyze-upload` — Multipart upload for `image` (PNG/JPG/WEBP/BMP OCR) or `pdf`/`document` (Authenticated).
- `POST /api/investigations/preview-analyze` — Public rate-limited text preview for the Landing Page.
- `GET /api/investigations` — List current user's private investigations (supports `verdict`, `category`, `saved_only`, `search`).
- `GET /api/investigations/demos` — List clearly labeled read-only demonstration cases.
- `GET /api/investigations/{id}` — Full granular claim spans, math checks, manipulation flags, and evidence.
- `GET /api/investigations/{id}/evidence` — Evidence items for investigation `{id}`.
- `POST /api/investigations/{id}/save` — Toggle bookmark status.
- `DELETE /api/investigations/{id}` — Delete user's private investigation.

## Reports & Exports
- `GET /api/reports` — List user's reports (`saved_only` filter supported).
- `GET /api/reports/{id}` — Fetch 13-section report by report ID or investigation ID.
- `POST /api/reports/{id}/export` — Stream `pdf`, `markdown`, or `json` download.
- `POST /api/reports/{id}/share` — Enable/disable shareable read-only link (`share_token`).
- `GET /api/reports/shared/{share_token}` — Public read-only shared report view.

## Evidence Explorer, Dashboard & System
- `GET /api/evidence/sources` — Search and filter indexed Tier-1/Tier-2 knowledge corpus.
- `GET /api/dashboard/stats` — Aggregated KPIs, distributions, timeline, and system capabilities.
- `GET /api/dashboard/activity` — Recent investigation feed.
- `GET /api/system/health` — Liveness probe.
- `GET /api/system/capabilities` — Live runtime configuration & mode disclosure.
