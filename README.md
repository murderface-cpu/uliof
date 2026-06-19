# Haki Yetu

> *Our Rights* - Confidential support, legal aid, and safe pathways for women in Nakuru's informal settlements.

Production-ready enterprise platform per the June 2026 spec: Django 5 + DRF backend with 9 apps, Vue 3 + Vite + Pinia SPA frontend, bilingual (EN / SW), Kenya Data Protection Act 2019 compliant.

## Stack

| Layer | Technology |
| --- | --- |
| Backend | Django 5.0 · DRF 3.15 · SimpleJWT · drf-spectacular |
| Auth | Email login · JWT · TOTP MFA · account lockout · anonymous sessions |
| Database | PostgreSQL 16 (prod) / SQLite (dev) |
| Async | Celery 5 · Redis 7 · django-celery-beat |
| Storage | S3 / R2 (prod) / local (dev) |
| Frontend | Vue 3 · Vite 5 · Pinia · Vue Router 4 · Vue I18n · Tailwind 3 · lucide-vue-next |
| Maps / charts | Leaflet · Chart.js |
| Container | Docker + Docker Compose |
| Web server | Gunicorn (API) · Nginx (static + reverse proxy) |

## Layout

```
uliwof/
├── backend/                  Django project
│   ├── config/              settings (base/dev/prod/test), urls, wsgi, asgi, celery
│   ├── apps/
│   │   ├── accounts/        User, Role, MFA, AuditLog, AnonymousSession, auth views
│   │   ├── cases/           Case, CaseType, CaseUpdate, CaseDocument, CaseSafety, CaseReferral
│   │   ├── resources/       Resource, ResourceCategory, ResourceTag
│   │   ├── events/          Event, EventRegistration
│   │   ├── reports/         FieldReport, ImpactMetric, DonorReport (Celery PDF)
│   │   ├── referrals/       Organisation, Service, ReferralRequest (GeoJSON map)
│   │   ├── cms/             Page, Hero, Announcement
│   │   ├── notifications/   Notification (in-app/email/sms), Africa's Talking
│   │   └── analytics/       PageView, Event, KPI rollup
│   ├── core/                shared: models, permissions, pagination, exception handler, middleware
│   ├── api/v1/              URL aggregation
│   ├── templates/           Django admin overrides (placeholder for now)
│   ├── requirements/        base / development / production
│   ├── Dockerfile
│   └── manage.py
├── frontend/                 Vue 3 SPA
│   ├── src/
│   │   ├── components/      base/ (AppButton, AppCard, AppInput, AppModal, AppToast, AppBadge, AppSkeleton, AppPagination) · layout/ (Navbar, Footer) · shared/ (QuickExitBtn, LanguageToggle, EmergencyBanner)
│   │   ├── composables/     (placeholder for shared hooks)
│   │   ├── stores/          auth, cases, resources, ui (Pinia)
│   │   ├── router/          routes + guards
│   │   ├── services/        api.js (axios + JWT interceptor) + per-domain service files
│   │   ├── views/           public/ · auth/ · intake/ · dashboard/ · admin/
│   │   ├── i18n/            en.json + sw.json + index.js
│   │   ├── utils/           constants, formatters, validators
│   │   ├── App.vue
│   │   └── main.js
│   ├── tailwind.config.js   Haki Yetu brand tokens (clay / teal / amber / ivory / basalt)
│   ├── vite.config.js
│   ├── nginx.conf
│   └── package.json
├── nginx/                   dev nginx config
├── docker-compose.yml       postgres, redis, backend, celery, celery-beat, frontend
├── README.md
└── spec.md                  original specification
```

## Quick start (local dev, no Docker)

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements/development.txt

# Copy and edit .env (defaults work for local SQLite)
cp .env.example .env

python manage.py migrate
python manage.py seed_demo --flush   # demo data (idempotent)
python manage.py runserver
```

Backend will be available at `http://127.0.0.1:8000`. Docs at `/api/docs/`. Admin at `/admin/`.

### 2. Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

SPA at `http://127.0.0.1:5173`. Vite proxies `/api` and `/media` to the backend.

### 3. Docker Compose (full stack)

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

This brings up: Postgres 16, Redis 7, Django + Gunicorn, Celery worker, Celery beat, and the Vue SPA via Nginx.

## Demo accounts

After `seed_demo`:

| Email | Password | Role |
| --- | --- | --- |
| `admin@hakiyetu.org` | `Demo!Pass2026` | Super Admin |
| `officer.kaptembwo@hakiyetu.org` | `Demo!Pass2026` | Case Officer |
| `paralegal.mwariki@hakiyetu.org` | `Demo!Pass2026` | Paralegal |
| `field.kivumbini@hakiyetu.org` | `Demo!Pass2026` | Field Officer |
| `content@hakiyetu.org` | `Demo!Pass2026` | Content Manager |
| `donor@foundsa.org` | `Demo!Pass2026` | Donor |

## API surface (highlights)

All endpoints under `/api/v1/`:

- **Auth** - register, login, MFA verify, refresh, logout, /me, password reset, anonymous session
- **Cases** - list/create/get/update + nested: `updates`, `documents`, `safety`, `referral`, `escalate`, `close`, `reopen`, `my`, `anonymous/`, `anonymous/{token}/`
- **Resources** - list/detail/featured/categories
- **Events** - list/upcoming/{id}/register/
- **Reports** - field (CRUD), impact (summary, by-settlement), donor (list/generate)
- **Referrals** - organisations (incl. `/map` GeoJSON), services, request
- **CMS** - pages, hero (active), announcements
- **Notifications** - list/mark read/mark all read
- **Analytics** - `/kpi/`, `/track/`
- **System** - `/health/`, `/`, `/api/docs/`, `/api/schema/`

All write endpoints accept / return the standard envelope:

```json
{ "status": "success", "data": …, "meta": { "count": …, "page": … } }
{ "status": "error", "code": "CODE", "message": "…", "field_errors": {} }
```

## Kenya Data Protection Act 2019 compliance

- All PII flows through standard Django fields with PII fields marked (extension point for `django-encrypted-fields`).
- Soft-delete via `SoftDeleteModel` (right-to-erasure workflow).
- Anonymous cases tracked by SHA-256 hashed token (one-way).
- Anonymous sessions expire after 90 days (configurable), purged by `purge_anonymous_sessions` Celery task.
- Audit log is append-only (no updates or deletes, even for superadmin - enforced in `AuditLog.save` and admin).
- Right-to-erasure endpoint: `DELETE /api/v1/auth/me/` anonymises and disables the user.
- Data retention constants: `DATA_RETENTION_DAYS_CASE=2555` (7y), `DATA_RETENTION_DAYS_ANONYMOUS=90`.

## Accessibility & performance

- WCAG 2.1 AA target: skip-to-content link, ARIA labels, focus management in modals, colour contrast ≥ 4.5:1 for body text.
- Quick Exit button on every page: clears `localStorage`/`sessionStorage`, replaces browser history, redirects to Google.
- Bilingual UI via Vue I18n with `localStorage` persistence + browser fallback.
- Vite code-splitting by route + manual vendor chunks (vue, charts, leaflet, forms).
- Tailwind purge + compressed CSS via PostCSS.

## Deployment notes

- **Frontend**: `npm run build` → `dist/` served by Nginx (see `frontend/nginx.conf` for SPA fallback + `/api` proxy).
- **Backend**: Gunicorn behind Nginx, Sentry for monitoring, S3/R2 for media in production.
- **CI/CD**: GitHub Actions workflow per spec section 13 (placeholders - wire to your registry).
- **Kubernetes**: 3 Django replicas, 2 Celery workers, 1 Celery beat CronJob, HPA on CPU 70%.

## Documentation

All project documentation lives in `docs/`:

- **[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)** - system overview, backend/frontend layout, data model, design decisions
- **[`docs/API_REFERENCE.md`](docs/API_REFERENCE.md)** - every endpoint, request/response shapes, error codes
- **[`docs/SECURITY.md`](docs/SECURITY.md)** - threat model, Kenya DPA 2019 alignment, safeguarding, incident response
- **[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)** - local dev, production hardening, Kubernetes, CI/CD, backups, rollback
- **[`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md)** - branching, testing, i18n, accessibility, working with sensitive data
- **[`CHANGELOG.md`](CHANGELOG.md)** - release notes

See [`docs/README.md`](docs/README.md) for a task-oriented index.

## License

© 2026 Haki Yetu. All rights reserved.
