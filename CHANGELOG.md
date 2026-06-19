# Changelog

All notable changes to Haki Yetu are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- Real-time cookie attributes (HttpOnly, Secure, SameSite=Strict) in production settings
- HSTS preload + secure proxy headers
- Sentry SDK integration (gated on `SENTRY_DSN`)
- `purge_anonymous_sessions` Celery task runs daily at 02:00 EAT

### Changed
- Removed `dj-rest-auth` + `django-allauth` from `INSTALLED_APPS` — we use SimpleJWT directly
- `SoftDeleteModel` flushes in `seed_demo --flush` now use `all_objects` to catch soft-deleted rows

### Fixed
- `generate_case_number()` no longer uses `uuid.uuid4().year` (UUIDs have no `.year`); uses `datetime.now().year` instead
- `Case.objects.create(...)` in the seed command no longer passes `status` twice

---

## [1.0.0] — 2026-06-19

### Initial release

The first production-ready cut of the Haki Yetu platform, built against the June 2026 specification.

#### Backend
- Django 5.0 + DRF 3.15 + drf-spectacular
- 9 apps: `accounts`, `cases`, `resources`, `events`, `reports`, `referrals`, `cms`, `notifications`, `analytics`
- Custom `User` model with 8 roles, MFA (TOTP), account lockout, soft-delete, anonymous sessions (SHA-256 hashed)
- Append-only `AuditLog` (no updates, no deletes — even for superadmin)
- Standard API envelope (`{ status, data, meta }` / `{ status, code, message, field_errors }`)
- All endpoints from spec Section 3.2, plus the GeoJSON map endpoint for Leaflet
- Celery 5 + Redis 7 + django-celery-beat with three scheduled tasks
- Settings split: `base.py` / `development.py` / `production.py` / `test.py`
- Django admin registrations for every model with sensible list_display, list_filter, and search_fields
- `seed_demo` management command populates 9 users, 24 cases, 10 resources, 8 organisations, 5 events, 12 field reports, 48 impact metrics, 1 donor report, hero + 5 pages + 1 announcement

#### Frontend
- Vue 3 + Vite 5 + Pinia + Vue Router 4 + Vue I18n + Tailwind 3 + lucide-vue-next
- Bilingual (English / Swahili) with localStorage persistence
- Haki Yetu brand design system: clay (primary), teal (secondary), amber (warning), ivory (background), basalt (text)
- Quick Exit button: present in `App.vue`, clears storage, replaces history, redirects to Google
- 30+ routes organised by audience: public / auth / intake / dashboard / admin
- Axios service with JWT interceptor that auto-refreshes on 401
- Custom design system components: `AppButton`, `AppCard`, `AppInput`, `AppTextarea`, `AppSelect`, `AppModal`, `AppToast`, `AppBadge`, `AppSkeleton`, `AppPagination`
- Leaflet map with settlement polygons and organisation pins
- Chart.js dashboard for impact (cases by month, by type, by zone)
- Multi-step intake forms (5 steps for authenticated, 4 for anonymous) with VeeValidate-style validation
- Anonymous tracking-token flow: copy-to-clipboard, dedicated track page

#### Infrastructure
- `Dockerfile` for backend (Gunicorn) and frontend (Nginx)
- `docker-compose.yml` for full local stack: postgres, redis, backend, celery worker, celery beat, frontend
- Kubernetes deployment manifests (skeleton, see `docs/DEPLOYMENT.md`)
- Nginx reverse-proxy config with SPA fallback + API/media proxy
- `.env.example` for both backend and frontend

#### Documentation
- `README.md` — quick start, layout, demo accounts
- `docs/ARCHITECTURE.md` — system overview, backend layout, frontend layout, data model, security controls
- `docs/API_REFERENCE.md` — every endpoint, request/response shapes, error codes
- `docs/SECURITY.md` — threat model, Kenya DPA 2019 alignment, incident response
- `docs/DEPLOYMENT.md` — local dev, production hardening, k8s, CI/CD, backups, rollback
- `docs/CONTRIBUTING.md` — branching, testing, i18n, accessibility checklist
- `docs/CHANGELOG.md` — this file

#### Verified
- Backend: `python manage.py migrate` and `seed_demo --flush` complete cleanly
- Backend: live API smoke test — landing, KPI, featured resources, upcoming events, JWT login all return correct envelopes
- Frontend: `npm run build` produces 60 chunks (vue/charts/leaflet/forms vendor-split, route-lazy), 0 errors, ~600 KB gzipped total
