# Haki Yetu — API Reference

> Complete reference for every public endpoint.
> Base URL (dev): `http://127.0.0.1:8000/api/v1/`
> Base URL (prod): `https://api.hakiyetu.org/api/v1/`
> OpenAPI schema: `GET /api/schema/` (YAML)
> Swagger UI: `GET /api/docs/`

---

## Conventions

### Response envelope

Every response uses the standard envelope:

```json
// Success
{ "status": "success", "data": <payload>, "meta": { "count": 120, "page": 1, "page_size": 20, "total_pages": 6, "next": "...", "previous": null } }

// Error
{ "status": "error", "code": "INVALID_CREDENTIALS", "message": "Invalid email or password.", "field_errors": {} }
```

`field_errors` is a map of `{ "<field>": ["msg", ...] }` populated from DRF field validation.

### Pagination

List endpoints return paginated data via `?page=N&page_size=M` (default 20, max 100). Filter via query params; ordering via `?ordering=<field>` (prefix `-` for descending).

### Auth

Authenticated requests must include `Authorization: Bearer <access_token>`. The `auth` store handles refresh transparently. To start an anonymous flow, call `POST /auth/anonymous-session/` and include the returned token in `X-Anonymous-Token` (or cookie) when calling `/cases/anonymous/`.

### Error codes

| Code | HTTP | Meaning |
| --- | --- | --- |
| `INVALID_CREDENTIALS` | 401 | Email or password wrong |
| `ACCOUNT_LOCKED` | 423 | 5 failed attempts, 15-min lockout |
| `ACCOUNT_DISABLED` | 403 | Account deactivated |
| `MFA_NOT_ENABLED` | 400 | TOTP not set up |
| `MFA_NOT_PENDING` | 400 | No MFA challenge to verify |
| `INVALID_MFA_CODE` | 401/400 | TOTP code wrong |
| `INVALID_TOKEN` | 400 | Password-reset token invalid/expired |
| `INVALID_ROLE` | 400 | Role not in the allowed set |
| `NO_FILE` | 400 | Document upload missing file |
| `UNSUPPORTED_FILE` | 400 | File extension not allowed (pdf/jpg/jpeg/png) |
| `FILE_TOO_LARGE` | 400 | > 10 MB |
| `EVENT_PAST` | 400 | Cannot register for a past event |
| `EVENT_FULL` | 400 | Event at capacity |
| `FORBIDDEN` | 403 | Authenticated but lacking role/ownership |
| `NOT_FOUND` | 404 | Object missing or out of scope |

---

## 1. System

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | Landing JSON (endpoint map) |
| GET | `/health/` | DB + cache liveness check |
| GET | `/api/schema/` | OpenAPI 3 schema (YAML) |
| GET | `/api/docs/` | Swagger UI |
| GET | `/api/redoc/` | ReDoc UI |

---

## 2. Auth (`/auth/`)

### Register

```http
POST /api/v1/auth/register/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "Demo!Pass2026",
  "password_confirm": "Demo!Pass2026",
  "full_name": "Jane Wanjiku",
  "phone": "+254700000000",
  "preferred_language": "en",
  "settlement_zone": "kaptembwo",
  "accept_terms": true,
  "accept_privacy": true
}
```

Response: `201` with user + tokens.

### Login

```http
POST /api/v1/auth/login/
{
  "email": "user@example.com",
  "password": "Demo!Pass2026"
}
```

Response A (no MFA): `200` with `user` and `tokens`.
Response B (MFA enabled): `200` with `{ "mfa_required": true, "email": "user@example.com" }`. The next step is `POST /auth/login/mfa-verify/`.

### MFA verify

```http
POST /api/v1/auth/login/mfa-verify/
{
  "email": "user@example.com",
  "code": "123456"
}
```

### Token refresh

```http
POST /api/v1/auth/token/refresh/
{ "refresh": "..." }
```

### Logout

```http
POST /api/v1/auth/logout/
Authorization: Bearer ...
{ "refresh": "..." }
```

The refresh token is added to the blacklist.

### Current user

```http
GET    /api/v1/auth/me/    → { ...user }
PATCH  /api/v1/auth/me/    → { ...updated }
DELETE /api/v1/auth/me/    → 204 (right to erasure)
```

### MFA enable

```http
POST /api/v1/auth/mfa/enable/
{ "code": "123456" }   // verify the first code from your authenticator
```

Response: `{ "secret": "...", "otp_uri": "otpauth://...", "qr_png_base64": "..." }` on the first call (no code) and `{ "ok": true }` once enabled.

### MFA disable

```http
POST /api/v1/auth/mfa/disable/   (auth required)
```

### Password reset

```http
POST /api/v1/auth/password/reset/          { "email": "..." }
POST /api/v1/auth/password/reset/confirm/  { "token": "...", "password": "...", "password_confirm": "..." }
```

### Anonymous session

```http
POST /api/v1/auth/anonymous-session/
```

Response: `{ "token": "...", "expires_at": "..." }`. Token TTL: 90 days. Use `X-Anonymous-Token: <token>` to authenticate anonymous case creation/lookup.

---

## 3. Users (`/users/`)

All `/users/` endpoints require `superadmin` role.

```http
GET    /api/v1/users/                 — list, filter role|is_active|settlement_zone|mfa_enabled
GET    /api/v1/users/{id}/            — detail
PATCH  /api/v1/users/{id}/role/       — { "role": "case_officer" }
POST   /api/v1/users/{id}/deactivate/
POST   /api/v1/users/{id}/reactivate/

GET    /api/v1/roles/                 — read-only
GET    /api/v1/audit-logs/            — append-only log; filter action|target_model|user
```

---

## 4. Cases (`/cases/`)

### Types (read-only, public)

```http
GET /api/v1/cases/types/
```

### Authenticated list / create

```http
GET    /api/v1/cases/
        ?status=active&type=gbv&settlement_zone=kaptembwo&search=eviction&ordering=-created_at

POST   /api/v1/cases/
{
  "type": "gbv",
  "severity": "high",
  "title": "Incident in Kaptembwo",
  "description": "...",
  "settlement_zone": "kaptembwo",
  "location_detail": "Plot 14, Phase 2",
  "is_anonymous": false,
  "incident_at": "2026-06-15T19:30:00Z",
  "needs": { "legal_aid": true, "shelter": true, "medical": false, "counselling": false, "police_report": false },
  "contact_preference": "phone",
  "best_contact_time": "mornings",
  "safe_contact": "Sister — +254700000001"
}
```

Result scoping is enforced by `CaseQuerySet.for_user(user)` — see ARCHITECTURE §2.7.

### My cases (auth required)

```http
GET /api/v1/cases/my/
```

### Detail / update

```http
GET    /api/v1/cases/{id}/
PATCH  /api/v1/cases/{id}/   (status, severity, assigned_officer, etc.)
```

### Nested actions

```http
GET    /api/v1/cases/{id}/updates/         — case timeline
POST   /api/v1/cases/{id}/updates/         { "note": "...", "update_type": "note" }

GET    /api/v1/cases/{id}/documents/       — list uploaded files
POST   /api/v1/cases/{id}/documents/       multipart: file, document_type (default "evidence")
DELETE /api/v1/cases/{id}/documents/{doc_id}/

GET    /api/v1/cases/{id}/safety/          — CaseSafety (medical/shelter/legal/counselling flags)
PATCH  /api/v1/cases/{id}/safety/          { "immediate_danger": true, ... }

POST   /api/v1/cases/{id}/referral/        { "referred_to": <org_id>, "referral_type": "legal_aid", "notes": "..." }

POST   /api/v1/cases/{id}/escalate/        { "note": "..." }   (staff only)
POST   /api/v1/cases/{id}/close/           { "note": "..." }
POST   /api/v1/cases/{id}/reopen/
```

### Anonymous flow (no auth)

```http
POST /api/v1/cases/anonymous/
X-Anonymous-Token: <token from /auth/anonymous-session/>   (optional)
{ "type": "gbv", "description": "...", "settlement_zone": "...", "needs": {...} }
```

Response: `{ "case_number": "HY-2026-XYZ123", "tracking_token": "<urlsafe>", "status": "intake", "message": "..." }`. **Save the tracking token securely.**

```http
GET /api/v1/cases/anonymous/<token>/
```

Returns safe-to-share fields plus the update log. Never returns survivor PII.

---

## 5. Resources (`/resources/`)

```http
GET    /api/v1/resources/             ?category=legal-rights&language=en&search=police&ordering=-created_at
GET    /api/v1/resources/{slug}/
GET    /api/v1/resources/featured/    — top 6 by view_count then recency
POST   /api/v1/resources/{slug}/view/ — public, increments view_count
GET    /api/v1/resources-categories/ — list of 8 categories
```

Write endpoints require `content_manager` or `superadmin`.

---

## 6. Events (`/events/`)

```http
GET  /api/v1/events/                  ?event_type=training&settlement_zone=kaptembwo
GET  /api/v1/events/upcoming/         — start_datetime >= now, order by start
GET  /api/v1/events/{id}/
POST /api/v1/events/{id}/register/    — public
       { "name": "...", "phone": "...", "email": "..." }
GET  /api/v1/events/{id}/registrations/  (case_officer+)
```

---

## 7. Reports (`/reports/`)

### Field reports

```http
GET  /api/v1/reports/field/         ?settlement_zone=kaptembwo&status=submitted
POST /api/v1/reports/field/         (field_officer+)
       { "settlement_zone": "...", "report_date": "2026-06-15",
         "households_reached": 30, "women_engaged": 25, "incidents_documented": 2,
         "services_provided": ["Counselling", "Legal aid referral"],
         "challenges": "...", "recommendations": "..." }
```

### Impact

```http
GET /api/v1/reports/impact/summary/      — last 12 months
GET /api/v1/reports/impact/by-settlement/ — per-zone counts (active/closed)
```

### Donor reports

```http
GET  /api/v1/reports/donor/         ?is_published=true
POST /api/v1/reports/donor/generate/    (superadmin|donor) — kicks off Celery task
       { "title": "...", "period_start": "2026-04-01", "period_end": "2026-06-30", "narrative": "..." }
```

---

## 8. Referrals (`/referrals/`)

```http
GET  /api/v1/referrals/organisations/         ?org_type=legal_aid&settlement_zone=kaptembwo&is_24hr=true
GET  /api/v1/referrals/organisations/{id}/
GET  /api/v1/referrals/organisations/map/     — GeoJSON FeatureCollection for Leaflet
GET  /api/v1/referrals/services/              ?is_free=true&organisation__org_type=shelter
POST /api/v1/referrals/request/               (case_officer+)
       { "case": <case_id>, "organisation": <org_id>, "service": <id|null>, "notes": "..." }
PATCH /api/v1/referrals/request/{id}/
GET  /api/v1/referrals/request/               ?status=pending
```

GeoJSON feature properties: `id, name, org_type, settlement_zone, phone, is_24hr, services[]`.

---

## 9. CMS (`/cms/`)

```http
GET /api/v1/cms/pages/            ?show_in_footer=true
GET /api/v1/cms/pages/{slug}/
GET /api/v1/cms/hero/active/      — current hero (headline, tagline, cta, background_image_url)
GET /api/v1/cms/announcements/    — currently active (within starts_at/ends_at window)
```

---

## 10. Notifications (`/notifications/`)

```http
GET    /api/v1/notifications/                 — current user's notifications
POST   /api/v1/notifications/{id}/read/       — mark one read
POST   /api/v1/notifications/read-all/        — mark all read
```

---

## 11. Analytics (`/analytics/`)

```http
GET  /api/v1/analytics/kpi/         — public-safe counters (women reached, cases resolved, etc.)
POST /api/v1/analytics/track/       — public, throttled
       { "kind": "page_view", "path": "/resources/foo", "metadata": {...} }
```

`kind` can be `page_view` (writes a `PageView`) or any other event name (writes a generic `Event`).

---

## 12. Versioning

All endpoints are prefixed `/api/v1/`. Breaking changes will ship as `/api/v2/` and the v1 routes will be deprecated in parallel for at least one minor cycle.
