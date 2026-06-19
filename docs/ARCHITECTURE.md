# Haki Yetu - Architecture

> Confidential support, legal aid, and safe pathways for women in Nakuru's informal settlements.
> *"Haki Yetu"* - *Our Rights* in Swahili.

This document explains the system architecture, design decisions, and how the pieces fit together. It is meant for engineers joining the project, security reviewers, and future maintainers.

---

## 1. System overview

```
┌──────────────────────────────────────────────────────────────────────────┐
│                            Internet / users                               │
└──────────────────────────────────────────────────────────────────────────┘
                                    │
                          ┌─────────▼──────────┐
                          │  Cloudflare (WAF,  │
                          │  CDN, DDoS)        │
                          └─────────┬──────────┘
                                    │
                          ┌─────────▼──────────┐
                          │  Nginx (TLS termi- │
                          │  nation, gzip,     │
                          │  static, SPA)      │
                          └────┬──────────┬────┘
                               │          │
              ┌────────────────▼──┐  ┌────▼──────────────────┐
              │  Vue 3 SPA        │  │  Django + Gunicorn    │
              │  (static files)   │  │  (REST API + admin)   │
              └───────────────────┘  └────┬──────────────────┘
                                          │
                       ┌──────────────────┼──────────────────┐
                       │                  │                  │
                ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐
                │ PostgreSQL  │    │  Redis 7    │    │  Celery     │
                │  16         │    │  (cache +   │    │  workers +  │
                │             │    │   broker)   │    │  beat       │
                └─────────────┘    └─────────────┘    └─────────────┘
                                          │
                                ┌─────────▼──────────┐
                                │  S3 / R2 (media)   │
                                │  SendGrid (email)  │
                                │  Africa's Talking  │
                                │  Sentry (errors)   │
                                └────────────────────┘
```

For local development the same diagram collapses to a single host running `runserver` + `npm run dev` (Vite proxies `/api` to Django).

---

## 2. Backend architecture

### 2.1 Project layout

The Django project follows a single-project, multi-app layout. Each app is a vertical slice of the domain (cases, resources, etc.) and exposes its own URLs, serializers, views, models, admin, and tasks. Cross-cutting concerns live in `core/`.

```
backend/
├── config/                # settings, urls, wsgi/asgi, celery
│   ├── settings/
│   │   ├── base.py        # shared settings
│   │   ├── development.py # local dev (SQLite, console email, debug toolbar)
│   │   ├── production.py  # production (Postgres, S3, Sentry, secure cookies)
│   │   └── test.py        # in-memory SQLite, locmem cache, eager Celery
│   ├── urls.py
│   ├── wsgi.py
│   ├── asgi.py
│   └── celery.py          # Celery app + beat schedule
│
├── core/                  # shared infrastructure
│   ├── models.py          # TimestampedModel, SoftDeleteModel, SoftDeleteQuerySet
│   ├── permissions.py     # IsSuperAdmin, IsCaseOfficerOrAbove, etc.
│   ├── pagination.py      # StandardPagination (envelope-aware)
│   ├── exceptions.py      # APIError + envelope-shaped handler
│   ├── middleware.py      # AuditLogMiddleware, AnonymousSessionMiddleware
│   ├── audit.py           # thread-local request context
│   ├── utils.py           # generate_case_number, hash_tracking_token
│   └── views.py           # HealthView, LandingView
│
├── api/v1/                # URL aggregation
│   └── urls.py
│
├── apps/
│   ├── accounts/          # User, Role, MFA, AuditLog, AnonymousSession
│   ├── cases/             # Case lifecycle (intake → closed)
│   ├── resources/         # Article / legal-guide library
│   ├── events/            # Community events & training
│   ├── reports/           # Field reports, impact metrics, donor reports
│   ├── referrals/         # Partner orgs + GeoJSON for the service map
│   ├── cms/               # Pages, hero, announcements
│   ├── notifications/     # In-app + email + SMS dispatch
│   └── analytics/         # Page view + custom event ingest, KPI rollup
│
├── templates/             # Django admin overrides (extensible)
├── static/                # collected static
├── media/                 # user uploads (git-kept via .gitkeep)
└── requirements/
    ├── base.txt
    ├── development.txt
    └── production.txt
```

### 2.2 Settings split

| File | Used by | What it overrides |
| --- | --- | --- |
| `base.py` | all | `INSTALLED_APPS`, DRF config, JWT config, cache, Celery, auth, logging, brand constants |
| `development.py` | `manage.py runserver`, `DEBUG=True` | SQLite, console email, CORS allow-all, debug toolbar, locmem cache |
| `production.py` | gunicorn, k8s | Postgres, S3, SendGrid SMTP, Sentry, secure cookies, HSTS |
| `test.py` | `pytest`, `manage.py test` | In-memory SQLite, locmem cache, eager Celery, password hashers |

Set `DJANGO_SETTINGS_MODULE=config.settings.production` (or `development`) in your environment.

### 2.3 Custom User model

`AUTH_USER_MODEL = "accounts.User"`. The custom `User` extends `AbstractBaseUser + PermissionsMixin`, with:

- `email` as USERNAME_FIELD
- `role` (8 choices) for role-based access
- `mfa_enabled`, `mfa_secret` (TOTP base32), `mfa_pending` for two-factor
- `failed_login_count`, `locked_until` for account lockout (5 strikes → 15-min lockout)
- `preferred_language` (en/sw)
- `settlement_zone` (one of the 5 informal settlements)
- `last_login_ip` for suspicious-login detection
- `terms_accepted_at`, `privacy_accepted_at` for Kenya DPA 2019 consent
- `is_anonymous_reporter` flag for sensitive flows

MFA uses TOTP via `pyotp` and a QR code generated from a base32 secret. The MFA flow is unconditional for staff roles in the spec; the implementation supports it on every account, gated on `mfa_enabled`.

### 2.4 Soft delete & right-to-erasure

`core.models.SoftDeleteModel` provides an `is_deleted` boolean with a custom manager that filters soft-deleted rows out of the default queryset. The `all_objects` manager exposes everything for hard-deletion paths (admin, seed scripts).

`DELETE /api/v1/auth/me/` performs a soft-delete + anonymisation:

```python
u.is_active = False
u.full_name = ""
u.phone = ""
u.email = f"deleted-{u.id}@anonymised.local"
u.set_unusable_password()
u.save()
```

Hard-deletion paths are reserved for admin / seed scripts and are never called from request handlers.

### 2.5 Append-only audit log

`apps.accounts.models.AuditLog` overrides `save()` to block updates to existing rows and overrides `delete()` to do nothing. Django admin is configured with `has_add_permission = False`, `has_change_permission = False`, `has_delete_permission = False` for the model - meaning even superadmin cannot edit or delete audit entries from the admin UI.

A `core.middleware.AuditLogMiddleware` attaches the current request to a thread-local so any model code can record an audit entry without prop drilling.

### 2.6 Standard API envelope

All responses (success and error) go through `core.exceptions.api_exception_handler` and `core.pagination.StandardPagination`:

```json
// Success
{ "status": "success", "data": …, "meta": { "count": …, "page": …, "page_size": …, "next": …, "previous": … } }

// Error
{ "status": "error", "code": "INVALID_CREDENTIALS", "message": "Invalid email or password.", "field_errors": {} }
```

DRF field-validation errors are mapped to `field_errors` automatically. `core.exceptions.APIError` lets you raise a typed error from any view with a stable `code`.

### 2.7 Custom permission classes

`core/permissions.py` defines role-based permission classes that read `request.user.role`:

- `IsSuperAdmin` - full access
- `IsContentManagerOrAbove` - CMS, resources, events
- `IsCaseOfficerOrAbove` - case management, referrals
- `IsFieldOfficerOrAbove` - case creation, field reports
- `IsPartnerOrgOrAbove` - partner directory access
- `IsDonorOrAbove` - read-only impact dashboards
- `IsOwnerOrSuperAdmin` - object-level ownership check

The `for_user(user)` query helper on `CaseQuerySet` enforces Section 6.4 case-data scoping:

- **superadmin** sees all cases
- **case_officer / paralegal / field_officer** see cases in their zone + assigned to them
- **donor** sees non-anonymous cases only
- **public survivor** sees only their own

### 2.8 Celery

`config/celery.py` defines the Celery app and three scheduled tasks:

| Task | Schedule | What it does |
| --- | --- | --- |
| `escalate_stale_cases` | daily 08:00 | Flags cases untouched for > 14 days as `escalated` + records an audit note |
| `generate_weekly_case_summary` | Mondays 07:00 | Emails each case officer a weekly summary |
| `purge_anonymous_sessions` | daily 02:00 | Removes anonymous sessions older than `ANONYMOUS_SESSION_TTL_DAYS=90` |

Event-driven tasks: `send_case_intake_confirmation`, `send_password_reset_email`, `generate_donor_report`.

In tests, `CELERY_TASK_ALWAYS_EAGER=True` runs tasks inline.

### 2.9 Storage

Development uses `FileSystemStorage` rooted at `backend/media/`. Production uses S3 / R2 via `django-storages` when `AWS_STORAGE_BUCKET_NAME` is set. Case documents are uploaded through `multipart/form-data` and stored with the case FK. The `CaseDocument.is_sensitive` flag is always True by default - the public API never returns a file URL for sensitive documents; downloads are audit-logged.

---

## 3. Frontend architecture

### 3.1 Project layout

```
frontend/src/
├── assets/                # static images / icons (placeholder for now)
├── components/
│   ├── base/              # AppButton, AppCard, AppInput, AppTextarea, AppSelect, AppModal, AppToast, AppBadge, AppSkeleton, AppPagination
│   ├── layout/            # TheNavbar, TheFooter
│   └── shared/            # QuickExitBtn, LanguageToggle, EmergencyBanner
├── composables/           # (extensibility point for shared hooks)
├── stores/                # Pinia: auth.js, cases.js, resources.js, ui.js
├── router/                # routes + guards
├── services/              # api.js + authService.js, caseService.js, resourceService.js
├── views/
│   ├── public/            # HomeView, AboutView, ResourcesView, ResourceDetailView, EventsView, GetHelpView, ReferralMapView, EmergencyView, ContactView, PageView, NotFoundView
│   ├── auth/              # LoginView, RegisterView, MfaVerifyView, PasswordResetView
│   ├── intake/            # CaseIntakeView, AnonymousIntakeView, TrackCaseView
│   ├── dashboard/         # DashboardView, MyCasesView, CaseDetailView, ImpactView, FieldReportView
│   └── admin/             # AdminView, UsersView, ContentView, EventsAdminView
├── i18n/                  # en.json, sw.json, index.js
├── utils/                 # constants.js, formatters.js, validators.js
├── App.vue
├── main.js
└── style.css              # Tailwind + brand tokens + Leaflet CSS
```

### 3.2 State management (Pinia)

| Store | Purpose |
| --- | --- |
| `auth` | User, access/refresh tokens, MFA pending state, login/register/logout, `refreshAccessToken()` for the axios interceptor |
| `cases` | List, current, pagination, filters, intake form submit, anonymous intake + tracking |
| `resources` | Resources, categories, featured; also exports `useEventsStore`, `useReferralStore`, `useCmsStore`, `useAnalyticsStore` for the home page |
| `ui` | Toasts, sidebar state |

State that needs to survive a refresh - `accessToken`, `refreshToken`, `user` - is mirrored to `localStorage` (`hy_token`, `hy_user`).

### 3.3 Axios + JWT

`services/api.js` configures axios with two interceptors:

- **Request** - attaches `Authorization: Bearer <accessToken>` from the `auth` store
- **Response** - on 401, calls `auth.refreshAccessToken()` once, then replays the original request. Concurrent 401s are queued and resolved after the single refresh.

This gives the SPA the rotation/refresh-token experience without requiring per-component logic.

### 3.4 Router & guards

`router/index.js` defines 30+ routes per spec Section 4.2. Three meta flags drive navigation:

- `meta.requiresAuth` - guards redirect to `/login?next=…`
- `meta.guestOnly` - authed users redirected to `/dashboard` (login/register)
- `meta.roles` - role-gated routes redirect to `/dashboard` if user lacks the role

`scrollBehavior` handles hash anchors and the back/forward cache.

### 3.5 i18n

`i18n/index.js` reads the locale from `localStorage` (`hy_lang`), falling back to the browser language, then `en`. The `LanguageToggle` component persists user choice on click.

All UI strings live in `en.json` and `sw.json` under namespaces: `nav`, `hero`, `auth`, `getHelp`, `emergency`, `resources`, `events`, `map`, `intake`, `dashboard`, `case`, `errors`, `common`, `quickActions`, `impact`, `featuredResources`, `upcomingEvents`, `footer`.

### 3.6 Design system

`tailwind.config.js` defines the full Haki Yetu brand palette as Tailwind colors:

- `clay` (primary - CTA, links) - `clay-400` `#C47A52` is the brand accent
- `clay-800` `#5C2F14` is the dark accent for headings
- `teal` (success, secondary CTA) - `teal-400` `#1D9E8C`
- `amber` (warning, highlight) - `amber-300` `#EFB84A`
- `ivory` (page background) - `ivory-100` `#F7F2E2`
- `basalt` (body text, muted) - `basalt-900` `#1A1815`

Fonts: **Playfair Display** (display, headings - 400/700 + 400 italic) and **Inter** (body - 300/400/500/600/700) loaded from Google Fonts in `index.html`.

Custom utility classes in `style.css`:
- `.container-page`, `.container-narrow` - width-constrained centred layouts
- `.btn` family - base button + variant + size modifiers
- `.field` / `.field-error` / `.label` - form primitives
- `.badge-{clay,teal,amber,red,basalt}` - status badges
- `.card` + `.card-hoverable` - surface card
- `.skip-link` - accessibility skip-to-content

### 3.7 Build & code splitting

`vite.config.js` configures route-level code splitting (via dynamic `import()` in router) and manual vendor chunks:

- `vendor-vue` (vue, vue-router, pinia) - 107 KB
- `vendor-charts` (chart.js, vue-chartjs) - 176 KB
- `vendor-leaflet` (leaflet) - 150 KB
- `vendor-forms` (vee-validate, yup)

The Vite dev server proxies `/api` and `/media` to `http://localhost:8000`, so SPA + API share an origin in development (no CORS friction).

---

## 4. Data model

### 4.1 User (accounts)

```
User
├── email (unique, login)
├── full_name, phone
├── preferred_language (en/sw)
├── settlement_zone (kaptembwo|rhonda|mwariki|kivumbini|flamingo|other)
├── role (8 choices)
├── mfa_enabled, mfa_secret, mfa_pending
├── is_active, is_staff
├── last_login_ip, failed_login_count, locked_until
├── terms_accepted_at, privacy_accepted_at
└── timestamps

UserProfile (1-1) - avatar, bio, organisation, title
Role - name, description, m2m permissions
AuditLog - append-only: user, action, target_model, target_id, metadata, ip, ua, timestamp
AnonymousSession - token_hash (sha256), expires_at, is_active, ip, ua
```

### 4.2 Case (cases)

```
Case
├── case_number (auto: HY-YYYY-XXXXXX)
├── status (intake|assessment|active|referred|escalated|resolved|closed)
├── type (gbv|land|custody|economic|health|child_rights|other)
├── severity (low|medium|high|critical)
├── title, description
├── survivor (FK User, nullable for anonymous)
├── assigned_officer (FK User, nullable)
├── settlement_zone, location_detail
├── is_anonymous, incident_at, closed_at
├── tracking_token_hash (sha256, anonymous only)
└── timestamps

CaseType - name, slug
CaseUpdate - case, author, note, update_type, metadata, created_at
CaseDocument - case, file, document_type, uploaded_by, is_sensitive, original_filename, size_bytes
CaseSafety - 1-1 case, immediate_danger, shelter/medical/legal_aid/counselling/police_report_needed, other_needs
CaseReferral - case, referred_to (Organisation), referral_type, status, notes, requested_by
```

### 4.3 Other apps

- **Resource / ResourceCategory / ResourceTag** - full-text searchable, view counter, category-scoped
- **Event / EventRegistration** - capacity, online/in-person, registration with auto user-fill
- **FieldReport / ImpactMetric / DonorReport** - programme measurement + donor reporting
- **Organisation / Service / ReferralRequest** - partner network + GeoJSON for the service map
- **Page / Hero / Announcement** - CMS, schedule-aware announcements
- **Notification** - kind (email/sms/in_app), status, read_at
- **PageView / Event** - analytics ingestion, KPI rollup endpoint

---

## 5. Security

See `docs/SECURITY.md` for the full threat model. Highlights:

- TLS at the edge (Cloudflare → Nginx)
- HSTS, secure cookies, X-Frame-Options, secure proxy headers in production
- CORS restricted to known frontend origin(s)
- Rate limiting on auth + intake endpoints (10 submissions/hour/IP for intake)
- 5-strike account lockout with 15-minute timeout
- Anonymous tracking tokens are SHA-256 hashed at rest
- Append-only audit log, even superadmin cannot edit/delete
- Right-to-erasure endpoint soft-deletes and anonymises PII
- 7-year case data retention, 90-day anonymous session retention
- MFA (TOTP) on every staff-capable role
- Cloudflare WAF in front of everything

---

## 6. Frontend design - a11y / i18n / performance

- WCAG 2.1 AA target: skip-to-content link, ARIA labels everywhere, focus management in `AppModal` (focus trap, Escape to close), color contrast ≥ 4.5:1 for body text
- Quick Exit button: present in `App.vue`, clears `localStorage` + `sessionStorage`, replaces browser history, redirects to Google - this is the spec's signature element
- `meta[name="robots"]` is set to `noindex,nofollow` on the Emergency page
- Bilingual via `vue-i18n` with localStorage persistence
- Lighthouse targets: Performance ≥ 85, FCP < 1.8s, LCP < 2.5s, TTI < 3.5s

Vite production build characteristics (current):

| Asset | Size (gzip) |
| --- | --- |
| `index.html` shell + entry | 162 KB (54 KB) |
| `vendor-vue` | 107 KB (42 KB) |
| `vendor-charts` | 176 KB (62 KB) |
| `vendor-leaflet` | 150 KB (43 KB) |
| Per-route chunks | 1–10 KB each |

Total initial payload for the home page is well under 200 KB gzipped before lazy chunks load.

---

## 7. Operational concerns

### 7.1 Logging

`LOGGING` in `base.py` configures a single console handler (`logging.StreamHandler`) with the `verbose` format. `apps` namespace logs at `DEBUG` when `DEBUG=True`. `django.db.backends` is muted to `WARNING` to avoid SQL noise in dev.

### 7.2 Health check

`GET /health/` returns 200 if both DB and cache are healthy, 503 otherwise. Wire this to your load balancer / k8s liveness probe.

### 7.3 Celery monitoring

`django_celery_results` stores task results in the DB. The `AdminView` includes a stub for `System Health`; in production this would surface task queue depth, failed task count, Redis memory, Sentry recent errors, and API p95 latency.

### 7.4 Backups

- Postgres: daily logical dump via `pg_dump` to S3 (not in this repo - configure per environment)
- Media: S3 versioning + lifecycle policy
- Audit log: append-only, replicated to cold storage

---

## 8. Future work

- Real `django-encrypted-fields` integration for PII columns (phone, full_name)
- Full Playwright suite for the 5 critical E2E paths in spec Section 12
- USSD integration via Africa's Talking
- Real PDF generation for `DonorReport` (weasyprint / reportlab)
- OAuth2 / SSO for partner organisations
- OpenSearch for the resource search backend (currently DRF `SearchFilter` with Postgres trigram)
