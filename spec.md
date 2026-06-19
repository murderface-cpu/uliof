# Haki Yetu - Website Specification
**Women's Rights in Nakuru Informal Settlements**
Version 1.0 | June 2026

---

## 1. Project Overview

### 1.1 Purpose

Haki Yetu ("Our Rights" in Swahili) is an enterprise web platform serving as the digital hub for advocating, documenting, and advancing the rights of women in Nakuru's informal settlements - including Kaptembwo, Rhonda, Mwariki, Kivumbini, and Flamingo. The platform connects survivors, paralegals, field officers, partner NGOs, donors, and the general public through a unified, secure, and bilingual (English/Swahili) interface.

### 1.2 Objectives

- Provide a publicly accessible resource hub on legal rights, health, economic empowerment, and safety for women in informal settlements.
- Enable secure, confidential intake and case tracking for gender-based violence (GBV) survivors and at-risk women.
- Aggregate and visualise field data collected by community health workers and paralegals across all targeted settlements.
- Facilitate donor reporting, programme dashboards, and partner organisation coordination.
- Comply with the Kenya Data Protection Act 2019 and international safeguarding standards.

### 1.3 Target Audiences

| Audience | Primary Need |
|---|---|
| Women in informal settlements | Know their rights, find help, report incidents |
| GBV survivors | Confidential intake, referral pathways, legal aid |
| Community paralegals / field officers | Case management, data collection, reporting |
| Partner NGOs and CBOs | Coordination, shared resources, referral network |
| Donors and funders | Programme impact dashboards, narrative reports |
| General public / media | Awareness, research, advocacy content |
| Platform administrators | User management, content, system health |

---

## 2. Technology Stack

### 2.1 Backend - Django

| Component | Technology |
|---|---|
| Framework | Django 5.x |
| API layer | Django REST Framework (DRF) 3.x |
| Authentication | dj-rest-auth + SimpleJWT (access/refresh tokens) |
| Multi-factor auth | django-two-factor-auth (TOTP) |
| Task queue | Celery 5.x + Redis 7 |
| Database (primary) | PostgreSQL 16 |
| Full-text search | PostgreSQL full-text search + `django-haystack` (optional Elasticsearch) |
| File storage | Django Storages → AWS S3 / Cloudflare R2 |
| Email | Django SMTP → SendGrid |
| SMS / USSD | Africa's Talking API integration |
| Caching | Redis (django-redis) |
| Monitoring | Sentry SDK, django-silk (dev), Prometheus exporter |
| Containerisation | Docker + Docker Compose |
| Reverse proxy | Nginx |
| WSGI server | Gunicorn |

### 2.2 Frontend - Vue.js

| Component | Technology |
|---|---|
| Framework | Vue 3 (Composition API) |
| Build tool | Vite 5.x |
| Router | Vue Router 4 |
| State management | Pinia |
| HTTP client | Axios (with JWT interceptors) |
| UI component base | Custom design system (see Section 7) |
| Forms & validation | VeeValidate + Yup |
| Internationalisation | Vue I18n (English / Swahili) |
| Charts & data viz | Chart.js 4 via vue-chartjs |
| Maps | Leaflet.js via vue-leaflet |
| Rich text | Tiptap 2 |
| Date handling | date-fns |
| Testing | Vitest + Vue Test Utils |
| E2E testing | Playwright |

### 2.3 Infrastructure

```
Internet
  └── Cloudflare (CDN, WAF, DDoS protection)
        └── Nginx (reverse proxy + SSL termination)
              ├── Vue 3 SPA (static build served by Nginx)
              └── Gunicorn → Django (API + admin)
                    ├── PostgreSQL 16
                    ├── Redis 7 (cache + Celery broker)
                    └── Celery workers (async tasks)
```

**Deployment targets:** Docker Compose (local dev), Kubernetes (production), with CI/CD via GitHub Actions.

---

## 3. Django Application Architecture

### 3.1 Django Project Structure

```
haki_yetu/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── test.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── accounts/          # Users, roles, MFA, audit log
│   ├── cases/             # GBV case intake and tracking
│   ├── resources/         # Articles, legal guides, documents
│   ├── events/            # Community events and training
│   ├── reports/           # Impact data, field data, donor reports
│   ├── referrals/         # Partner network and referral pathways
│   ├── cms/               # CMS pages, hero content, announcements
│   ├── notifications/     # In-app, email, SMS notifications
│   └── analytics/         # Usage metrics, programme KPIs
├── api/
│   └── v1/
│       └── urls.py        # API route aggregation
├── core/
│   ├── models.py          # Abstract base models (timestamps, soft delete)
│   ├── permissions.py     # Custom DRF permission classes
│   ├── pagination.py      # Standard pagination config
│   ├── exceptions.py      # Custom exception handlers
│   └── utils.py
├── static/
├── media/
├── templates/             # Admin overrides, email templates
├── manage.py
└── requirements/
    ├── base.txt
    ├── development.txt
    └── production.txt
```

### 3.2 Django Apps Detail

#### `accounts` App

**Models:**
- `User` - extends `AbstractBaseUser`; fields: email (login), phone, preferred_language, settlement_zone, is_anonymous_reporter, mfa_enabled, last_login_ip
- `Role` - name, permissions (M2M to Django permissions)
- `UserProfile` - avatar, bio, organisation, title
- `AuditLog` - user, action, target_model, target_id, ip_address, timestamp
- `AnonymousSession` - token, created_at, expires_at (for anonymous case intake)

**API Endpoints:**
```
POST   /api/v1/auth/register/
POST   /api/v1/auth/login/
POST   /api/v1/auth/login/mfa-verify/
POST   /api/v1/auth/token/refresh/
POST   /api/v1/auth/logout/
POST   /api/v1/auth/password/reset/
POST   /api/v1/auth/password/reset/confirm/
GET    /api/v1/auth/me/
PATCH  /api/v1/auth/me/
POST   /api/v1/auth/mfa/enable/
POST   /api/v1/auth/mfa/disable/
POST   /api/v1/auth/anonymous-session/
GET    /api/v1/users/                    (admin)
GET    /api/v1/users/{id}/               (admin)
PATCH  /api/v1/users/{id}/role/          (admin)
```

**Roles & Permissions:**

| Role | Key Capabilities |
|---|---|
| `superadmin` | Full system access |
| `content_manager` | Create/edit CMS, resources, events |
| `case_officer` | View/manage assigned cases, referrals |
| `field_officer` | Create cases, submit field reports |
| `paralegal` | Case intake, legal aid assignment |
| `partner_org` | View shared referrals, upload resources |
| `donor` | Read-only impact dashboards |
| `public` | Anonymous read of public content |

---

#### `cases` App

**Models:**
- `Case` - case_number (auto), status, type, severity, survivor (FK User nullable), assigned_officer (FK User), settlement_zone, description, is_anonymous, created_at, updated_at, closed_at
- `CaseType` - name (GBV, Land Rights, Child Custody, Economic Abuse, etc.), slug
- `CaseUpdate` - case (FK), author (FK User), note, update_type (status_change, note, escalation), timestamp
- `CaseDocument` - case (FK), file, document_type, uploaded_by, is_sensitive
- `CaseSafety` - case (FK), immediate_danger, shelter_needed, medical_needed, legal_aid_needed
- `CaseReferral` - case (FK), referred_to (FK Organisation), referral_type, status, notes

**Status Lifecycle:**
```
INTAKE → ASSESSMENT → ACTIVE → REFERRED → RESOLVED | CLOSED
                              ↘ ESCALATED ↗
```

**API Endpoints:**
```
POST   /api/v1/cases/
GET    /api/v1/cases/
GET    /api/v1/cases/{id}/
PATCH  /api/v1/cases/{id}/
POST   /api/v1/cases/{id}/updates/
GET    /api/v1/cases/{id}/updates/
POST   /api/v1/cases/{id}/documents/
DELETE /api/v1/cases/{id}/documents/{doc_id}/
POST   /api/v1/cases/{id}/referral/
PATCH  /api/v1/cases/{id}/safety/
GET    /api/v1/cases/my/                  (authenticated survivor)
POST   /api/v1/cases/anonymous/           (no auth, returns session token)
GET    /api/v1/cases/anonymous/{token}/
```

**Celery Tasks:**
- `send_case_intake_confirmation` - SMS/email on new case
- `escalate_stale_cases` - daily task; flag cases unchanged > 14 days
- `generate_weekly_case_summary` - for case officers
- `purge_anonymous_sessions` - nightly; remove expired sessions

---

#### `resources` App

**Models:**
- `Resource` - title, title_sw (Swahili), body (RichText), category (FK), tags (M2M), author (FK User), is_published, language, featured_image, download_file, view_count, created_at
- `ResourceCategory` - name, name_sw, slug, icon, description
- `ResourceTag` - name, slug

**Categories:**
Legal Rights | Health & Reproductive Rights | Land & Housing | Economic Empowerment | Safety & Protection | Child Rights | Documentation Guides | Policy & Advocacy

**API Endpoints:**
```
GET    /api/v1/resources/
GET    /api/v1/resources/{slug}/
GET    /api/v1/resources/categories/
GET    /api/v1/resources/featured/
POST   /api/v1/resources/              (content_manager+)
PUT    /api/v1/resources/{slug}/       (content_manager+)
DELETE /api/v1/resources/{slug}/       (content_manager+)
POST   /api/v1/resources/{slug}/view/  (public, increments counter)
```

---

#### `events` App

**Models:**
- `Event` - title, title_sw, description, event_type (training, legal_clinic, community_meeting, webinar), location, settlement_zone, start_datetime, end_datetime, capacity, is_online, meeting_link, organiser (FK User/Org), image
- `EventRegistration` - event (FK), user (FK nullable), name, phone, email, attended

**API Endpoints:**
```
GET    /api/v1/events/
GET    /api/v1/events/upcoming/
GET    /api/v1/events/{id}/
POST   /api/v1/events/                      (content_manager+)
POST   /api/v1/events/{id}/register/        (public)
GET    /api/v1/events/{id}/registrations/   (case_officer+)
```

---

#### `reports` App

**Models:**
- `FieldReport` - submitted_by (FK User), settlement_zone, report_date, households_reached, women_engaged, incidents_documented, services_provided, challenges, recommendations, status
- `ImpactMetric` - metric_name, value, period_start, period_end, settlement_zone, source
- `DonorReport` - title, period, narrative (RichText), generated_by, pdf_file, is_published

**API Endpoints:**
```
POST   /api/v1/reports/field/
GET    /api/v1/reports/field/
GET    /api/v1/reports/field/{id}/
GET    /api/v1/reports/impact/
GET    /api/v1/reports/impact/summary/
GET    /api/v1/reports/impact/by-settlement/
GET    /api/v1/reports/donor/
GET    /api/v1/reports/donor/{id}/
POST   /api/v1/reports/donor/generate/      (async Celery task)
```

---

#### `referrals` App

**Models:**
- `Organisation` - name, org_type (legal_aid, shelter, hospital, police, ngo, cbo, government), settlement_zone, contact_name, phone, email, is_24hr, is_active, coordinates
- `Service` - organisation (FK), service_name, description, is_free, availability
- `ReferralRequest` - case (FK), organisation (FK), status, created_at, responded_at, outcome_notes

**API Endpoints:**
```
GET    /api/v1/referrals/organisations/
GET    /api/v1/referrals/organisations/{id}/
GET    /api/v1/referrals/services/
GET    /api/v1/referrals/map/          (returns GeoJSON for Leaflet)
POST   /api/v1/referrals/request/
PATCH  /api/v1/referrals/request/{id}/
```

---

### 3.3 Django Settings Configuration

```python
# config/settings/base.py - key settings

INSTALLED_APPS = [
    # Django core
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "rest_framework_simplejwt",
    "dj_rest_auth",
    "corsheaders",
    "storages",
    "django_celery_beat",
    "django_celery_results",
    "two_factor",
    "django_filters",
    # Local apps
    "apps.accounts",
    "apps.cases",
    "apps.resources",
    "apps.events",
    "apps.reports",
    "apps.referrals",
    "apps.cms",
    "apps.notifications",
    "apps.analytics",
]

AUTH_USER_MODEL = "accounts.User"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "core.pagination.StandardPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/minute",
        "user": "300/minute",
    },
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}

# Kenya Data Protection Act 2019 compliance
DATA_RETENTION_DAYS_CASE = 2555      # 7 years
DATA_RETENTION_DAYS_ANONYMOUS = 90
GDPR_COMPLIANT = True
SENSITIVE_FIELDS_ENCRYPTION = True  # django-encrypted-fields

LANGUAGE_CODE = "en"
LANGUAGES = [("en", "English"), ("sw", "Kiswahili")]
USE_I18N = True
USE_L10N = True
LOCALE_PATHS = [BASE_DIR / "locale"]
```

---

## 4. Vue.js Application Architecture

### 4.1 Vue Project Structure

```
frontend/
├── public/
│   ├── index.html
│   └── favicon.svg
├── src/
│   ├── assets/
│   │   ├── fonts/
│   │   ├── images/
│   │   └── icons/
│   ├── components/
│   │   ├── base/            # AppButton, AppCard, AppInput, AppModal, etc.
│   │   ├── layout/          # TheNavbar, TheFooter, TheSidebar, TheMobileMenu
│   │   ├── cases/           # CaseCard, CaseStatusBadge, CaseTimeline, IntakeForm
│   │   ├── resources/       # ResourceCard, ResourceGrid, CategoryFilter
│   │   ├── charts/          # ImpactBarChart, SettlementMap, CaseTrendLine
│   │   ├── referrals/       # ReferralMap, OrganisationCard, ServiceList
│   │   └── shared/          # EmergencyBanner, LanguageToggle, QuickExitBtn
│   ├── composables/
│   │   ├── useAuth.js
│   │   ├── useCases.js
│   │   ├── useResources.js
│   │   ├── useForm.js
│   │   ├── useToast.js
│   │   ├── useI18n.js
│   │   └── useAnalytics.js
│   ├── stores/
│   │   ├── auth.js
│   │   ├── cases.js
│   │   ├── resources.js
│   │   ├── notifications.js
│   │   └── ui.js
│   ├── router/
│   │   ├── index.js
│   │   └── guards.js
│   ├── services/
│   │   ├── api.js           # Axios instance + JWT interceptors
│   │   ├── authService.js
│   │   ├── caseService.js
│   │   ├── resourceService.js
│   │   └── reportService.js
│   ├── views/
│   │   ├── public/
│   │   │   ├── HomeView.vue
│   │   │   ├── AboutView.vue
│   │   │   ├── ResourcesView.vue
│   │   │   ├── ResourceDetailView.vue
│   │   │   ├── EventsView.vue
│   │   │   ├── GetHelpView.vue
│   │   │   ├── ReferralMapView.vue
│   │   │   ├── ContactView.vue
│   │   │   └── EmergencyView.vue
│   │   ├── auth/
│   │   │   ├── LoginView.vue
│   │   │   ├── RegisterView.vue
│   │   │   ├── MfaVerifyView.vue
│   │   │   └── PasswordResetView.vue
│   │   ├── intake/
│   │   │   ├── CaseIntakeView.vue       (authenticated)
│   │   │   └── AnonymousIntakeView.vue  (no login required)
│   │   ├── dashboard/
│   │   │   ├── DashboardView.vue
│   │   │   ├── MyCasesView.vue
│   │   │   ├── CaseDetailView.vue
│   │   │   ├── ImpactView.vue
│   │   │   └── FieldReportView.vue
│   │   └── admin/
│   │       ├── UserManagementView.vue
│   │       ├── ContentView.vue
│   │       ├── EventManagementView.vue
│   │       └── SystemHealthView.vue
│   ├── i18n/
│   │   ├── en.json
│   │   └── sw.json
│   ├── utils/
│   │   ├── formatters.js    # dates, phone numbers, case IDs
│   │   ├── validators.js
│   │   └── constants.js     # settlement zones, case types, status labels
│   ├── App.vue
│   └── main.js
├── vite.config.js
├── vitest.config.js
└── package.json
```

### 4.2 Vue Router Configuration

```javascript
// src/router/index.js

const routes = [
  // ── Public routes ──────────────────────────
  { path: "/",               component: HomeView,           name: "home" },
  { path: "/about",          component: AboutView,          name: "about" },
  { path: "/resources",      component: ResourcesView,      name: "resources" },
  { path: "/resources/:slug",component: ResourceDetailView, name: "resource-detail" },
  { path: "/events",         component: EventsView,         name: "events" },
  { path: "/get-help",       component: GetHelpView,        name: "get-help" },
  { path: "/referral-map",   component: ReferralMapView,    name: "referral-map" },
  { path: "/emergency",      component: EmergencyView,      name: "emergency" },
  { path: "/contact",        component: ContactView,        name: "contact" },

  // ── Auth routes ─────────────────────────────
  { path: "/login",          component: LoginView,          name: "login",    meta: { guestOnly: true } },
  { path: "/register",       component: RegisterView,       name: "register", meta: { guestOnly: true } },
  { path: "/mfa",            component: MfaVerifyView,      name: "mfa" },
  { path: "/password-reset", component: PasswordResetView,  name: "password-reset" },

  // ── Intake (sensitive) ───────────────────────
  { path: "/get-help/intake",          component: CaseIntakeView,       name: "intake",    meta: { requiresAuth: true } },
  { path: "/get-help/report-safely",   component: AnonymousIntakeView,  name: "anonymous-intake" },

  // ── Dashboard (role-gated) ───────────────────
  {
    path: "/dashboard",
    component: DashboardLayout,
    meta: { requiresAuth: true },
    children: [
      { path: "",        component: DashboardView,   name: "dashboard" },
      { path: "cases",   component: MyCasesView,     name: "my-cases" },
      { path: "cases/:id", component: CaseDetailView, name: "case-detail" },
      { path: "impact",  component: ImpactView,      name: "impact",   meta: { roles: ["case_officer", "superadmin", "donor"] } },
      { path: "field-report", component: FieldReportView, name: "field-report", meta: { roles: ["field_officer", "superadmin"] } },
    ],
  },

  // ── Admin (superadmin only) ─────────────────
  {
    path: "/admin-panel",
    component: AdminLayout,
    meta: { requiresAuth: true, roles: ["superadmin", "content_manager"] },
    children: [
      { path: "users",   component: UserManagementView },
      { path: "content", component: ContentView },
      { path: "events",  component: EventManagementView },
      { path: "system",  component: SystemHealthView, meta: { roles: ["superadmin"] } },
    ],
  },

  // ── Fallback ─────────────────────────────────
  { path: "/:pathMatch(.*)*", component: NotFoundView, name: "not-found" },
]
```

### 4.3 Pinia Stores

#### Auth Store (`stores/auth.js`)

```javascript
// State
{
  user: null,           // { id, email, name, role, settlement_zone, preferred_language }
  accessToken: null,
  refreshToken: null,
  mfaPending: false,
  isLoading: false,
  error: null,
}

// Actions
login(credentials)        // POST /auth/login/ → set tokens → fetch user
verifyMfa(code)           // POST /auth/login/mfa-verify/
logout()                  // POST /auth/logout/ → clear state
refreshAccessToken()      // Called by Axios interceptor on 401
fetchCurrentUser()        // GET /auth/me/
updateProfile(data)       // PATCH /auth/me/
```

#### Cases Store (`stores/cases.js`)

```javascript
// State
{
  cases: [],
  currentCase: null,
  pagination: { count: 0, next: null, previous: null },
  filters: { status: null, type: null, zone: null, search: "" },
  isLoading: false,
  submitting: false,
}

// Actions
fetchCases(params)
fetchCaseById(id)
createCase(payload)
updateCase(id, payload)
addCaseUpdate(caseId, note)
uploadDocument(caseId, file, type)
fetchAnonymousCase(token)
createAnonymousCase(payload)  // Returns session token
```

### 4.4 Axios API Service

```javascript
// src/services/api.js

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
})

// Request interceptor - attach JWT
api.interceptors.request.use((config) => {
  const token = useAuthStore().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Response interceptor - handle 401 token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      await useAuthStore().refreshAccessToken()
      return api(original)
    }
    return Promise.reject(error)
  }
)
```

---

## 5. Website Pages & Features

### 5.1 Public-Facing Pages

#### Home (`/`)

- Fullscreen hero with tagline in English and Swahili
- Quick-access strip: **Emergency Help** | **Report Safely (Anonymous)** | **Know Your Rights** | **Find a Service**
- Impact counter bar: women reached, cases resolved, settlements covered, partner organisations
- Featured resources grid (3 cards, latest articles)
- Upcoming events strip
- Testimonial carousel (anonymised, with consent)
- Partner logos footer strip
- Persistent Emergency Exit button (top-right, clears history, redirects to google.com)

#### Get Help (`/get-help`)

Structured as a needs-based decision tree:

```
"What kind of help do you need today?"
  ├── I am in immediate danger         → Emergency contacts (Nakuru GBV hotlines, police)
  ├── I want to report violence        → Intake options: Logged In | Anonymously
  ├── I need legal advice              → Legal aid finder + book paralegal
  ├── I need a safe place to stay      → Shelter finder (map + list)
  ├── I need health services           → Health facility finder
  └── I need to understand my rights   → Rights resource library
```

#### Resources (`/resources`)

- Category filter tabs (Legal Rights, Health, Land, Economic, etc.)
- Language toggle (EN / SW)
- Search bar with full-text query to DRF
- Grid of `ResourceCard` components: category badge, title, summary, download button (if file attached)
- Pagination

#### Referral Map (`/referral-map`)

- Interactive Leaflet map centred on Nakuru
- Settlement zones highlighted as polygons (Kaptembwo, Rhonda, Mwariki, Kivumbini, Flamingo)
- Pins for: legal aid centres, shelters, hospitals, police posts, CBOs
- Filter panel: service type, available now (24hr), free services only
- Selected pin detail panel: organisation name, services, phone, directions link

#### Emergency (`/emergency`)

Accessible in one tap from every page. Not indexed by search engines (meta `noindex`). Displays:
- National GBV Hotline: 1195 (24/7, free)
- Nakuru County GBV Unit
- Amani Counselling Centre
- Nakuru Level 5 Hospital GBV desk
- Nearest police station lookup (uses device geolocation)
- "Leave this page quickly" button (prominent, top and bottom)

---

### 5.2 Authentication Pages

#### Login (`/login`)

- Email + password form
- "Forgot password?" link
- MFA step renders if enabled (TOTP code input)
- Redirect to intended route after login
- Link to anonymous intake for users who don't want to create an account

#### Register (`/register`)

- Email, password, confirm password
- Name (optional - can use alias)
- Phone (optional, for SMS notifications)
- Preferred language toggle
- Settlement zone dropdown (optional)
- Terms of service checkbox (links to privacy policy compliant with Kenya Data Protection Act)
- On success: email verification link sent

---

### 5.3 Case Intake Forms

#### Authenticated Intake (`/get-help/intake`)

Multi-step form using VeeValidate:

**Step 1 - Type of Incident**
- Case type selector (GBV, Land, Economic Abuse, etc.)
- Date/time of incident
- Location (settlement zone + freetext address)

**Step 2 - Description**
- Describe what happened (rich textarea, min 30 chars)
- Is this ongoing? (toggle)
- Are you currently in danger? (yes/no → yes triggers emergency contacts overlay)

**Step 3 - Your Needs**
- Checkboxes: Legal aid | Shelter | Medical attention | Counselling | Police report assistance | Other
- Upload supporting documents (optional, 10MB max, accepted: .pdf .jpg .png)

**Step 4 - Contact Preferences**
- Preferred contact method: Phone | Email | In-person | Do not contact
- Best time to contact
- Safe person to contact if we cannot reach you (optional)

**Step 5 - Review & Submit**
- Summary of entries
- Data privacy statement
- Submit → Celery task sends confirmation SMS/email, case officer notified

#### Anonymous Intake (`/get-help/report-safely`)

Same form structure, but:
- No login required
- Name and contact fields are optional / can be pseudonymous
- On submit: returns a unique **Case Tracking Token** (UUID) displayed prominently
- Survivor saves the token to check status at `/get-help/report-safely/track`
- No account created; session-based privacy

---

### 5.4 Dashboard (Authenticated Users)

#### Overview Dashboard (`/dashboard`)

Role-aware rendering via `v-if="authStore.hasRole(...)"`:

| Widget | Visible to |
|---|---|
| My active cases count | All authenticated users |
| Cases requiring action | case_officer, superadmin |
| Pending referrals | case_officer, paralegal |
| Settlement impact summary chart | field_officer, superadmin |
| Field reports due this week | field_officer |
| Donor impact summary | donor, superadmin |
| Recent system notifications | All |

#### Case Detail (`/dashboard/cases/:id`)

- Case header: ID, type badge, status badge, severity badge, assigned officer
- Timeline component: chronological log of all `CaseUpdate` records
- Add update panel (case officer / assigned paralegal only)
- Documents tab: uploaded files with download and delete
- Safety needs panel: medical, shelter, legal flags
- Referral panel: linked organisations, referral status
- Escalate / Close / Reopen case actions

#### Impact Dashboard (`/dashboard/impact`)

Data visualisations powered by vue-chartjs:
- Bar chart: Cases by month (per settlement zone)
- Doughnut chart: Case types distribution
- Line chart: Resolution rate trend (12-month rolling)
- Choropleth-style settlement map: total cases per zone (Leaflet + colour scale)
- KPI cards: total women reached YTD, active cases, referrals made, closed cases
- Export to PDF button (triggers `/api/v1/reports/donor/generate/` Celery task)

#### Field Report Form (`/dashboard/field-report`)

- Settlement zone selector
- Report date picker
- Numeric inputs: households reached, women engaged, incidents documented
- Services provided (multi-select checkboxes)
- Challenges (freetext textarea)
- Recommendations (freetext textarea)
- Submit → saved to `FieldReport` model; admin notified

---

### 5.5 Admin Panel (`/admin-panel`)

#### User Management

- Data table: users, roles, status, last login
- Role assignment modal (dropdown of all `Role` objects)
- Deactivate / reactivate accounts
- Audit log viewer: filter by user, action, date range

#### Content Management

- Resource articles CRUD (Tiptap rich text editor, image upload, language toggle)
- Publish / unpublish toggle
- Scheduled publishing (set a future publish date)
- Event creation and management

#### System Health (`/admin-panel/system`)

- Celery task queue status (pending, active, failed tasks)
- Redis memory usage
- PostgreSQL connection pool status
- Recent error log from Sentry
- API response time chart (last 24 hours)

---

## 6. Security & Compliance

### 6.1 Authentication & Session Security

- JWT with short-lived access tokens (30 min) and rotating refresh tokens (7 days)
- TOTP-based MFA (mandatory for all staff roles)
- HTTP-only, Secure, SameSite=Strict cookies for refresh token storage
- Account lockout after 5 failed login attempts (15-minute timeout)
- IP-based suspicious login detection (flag + notify user)
- Anonymous sessions expire after 90 days and are purged by Celery

### 6.2 Data Protection (Kenya Data Protection Act 2019)

- All personally identifiable information (PII) encrypted at rest using `django-encrypted-fields`
- Case data stored for maximum 7 years then purged
- Data Processing Register maintained (DRF admin endpoint for DPO)
- Right to erasure endpoint: `DELETE /api/v1/auth/me/` triggers soft-delete and data anonymisation
- Data Processing Impact Assessment (DPIA) document maintained
- Privacy policy and consent recorded at registration
- Anonymous reporters explicitly exempt from PII storage requirements

### 6.3 Infrastructure Security

- Cloudflare WAF with OWASP ruleset
- Django `SECURE_HSTS_SECONDS`, `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`
- CORS restricted to production frontend domain
- Sensitive file downloads served via signed S3 presigned URLs (15-minute expiry)
- All case documents classified as sensitive - no public URLs
- Rate limiting on intake endpoints (10 submissions/hour per IP)
- Quick Exit button: clears `localStorage`, `sessionStorage`, replaces browser history, redirects to google.com

### 6.4 Safeguarding

- Case data accessible only to assigned officer + superadmin
- Field officers cannot view cases outside their settlement zone
- Anonymous case tokens are one-way hashed (SHA-256); not stored in plaintext
- Audit log is append-only (no delete permission, even for superadmin)
- All document downloads logged to `AuditLog`

---

## 7. Design System

### 7.1 Brand Identity

**Name:** Haki Yetu (Kiswahili: "Our Rights")

**Palette:**

| Token | Hex | Usage |
|---|---|---|
| `--clay-400` | `#C47A52` | Primary accent, CTAs, links |
| `--clay-800` | `#5C2F14` | Dark accent, headings |
| `--teal-400` | `#1D9E8C` | Success, confirmations, teal CTAs |
| `--amber-300` | `#EFB84A` | Warnings, highlights |
| `--ivory-100` | `#F7F2E2` | Page background |
| `--basalt-900` | `#1A1815` | Body text |
| `--basalt-500` | `#6B6760` | Muted/secondary text |

**Typography:**
- Display: Playfair Display (700 weight headings, 400 italic pull quotes)
- Body: Inter (300 light, 400 regular, 500 medium, 600 semibold)

**Signature element:** The Quick Exit button - present on every page, styled in a muted pill to avoid drawing attention, but functional in one tap. This is the platform's clearest statement of its purpose.

### 7.2 Core Vue Components

| Component | Props | Description |
|---|---|---|
| `AppButton` | `variant`, `size`, `loading`, `disabled` | Primary, outline, ghost, teal, danger variants |
| `AppCard` | `hoverable`, `padding` | Standard surface card |
| `AppInput` | `label`, `error`, `type`, `hint` | Form input with validation state |
| `AppTextarea` | `label`, `error`, `rows`, `hint` | Multi-line input |
| `AppSelect` | `label`, `options`, `error` | Dropdown select |
| `AppModal` | `title`, `size`, `closeable` | Accessible modal with focus trap |
| `AppToast` | Managed by `useToast()` | Success / error / warning notifications |
| `AppBadge` | `variant`, `size` | Status and category labels |
| `AppSkeleton` | `lines`, `type` | Loading placeholder |
| `AppPagination` | `count`, `page`, `pageSize` | API-linked pagination |
| `CaseStatusBadge` | `status` | Colour-mapped case status display |
| `QuickExitBtn` | - | Emergency page-leave button (always rendered in `App.vue`) |
| `LanguageToggle` | - | EN / SW switcher, persists to `localStorage` |
| `EmergencyBanner` | - | Dismissible hotline reminder on intake pages |

### 7.3 Responsive Breakpoints

| Breakpoint | Width | Layout |
|---|---|---|
| `xs` | < 480px | Single column, hamburger nav |
| `sm` | 480–768px | Single column, condensed nav |
| `md` | 768–1024px | Two-column where applicable |
| `lg` | 1024–1280px | Full layout |
| `xl` | > 1280px | Max-width container centred |

---

## 8. Internationalisation (i18n)

All UI strings externalised to `src/i18n/en.json` and `src/i18n/sw.json`. Key namespaces:

```json
{
  "nav": { "home": "Home", "getHelp": "Get Help", ... },
  "hero": { "headline": "Your Rights Are Real.", ... },
  "intake": { "stepTypes": "Type of Incident", ... },
  "cases": { "status": { "active": "Active", "resolved": "Resolved", ... } },
  "emergency": { "callNow": "Call Now - It's Free", ... },
  "errors": { "required": "This field is required", ... }
}
```

Django backend uses `gettext` for all model field `verbose_name` and validation error messages. API responses include a `lang` query parameter override (e.g. `/api/v1/resources/?lang=sw`).

---

## 9. API Conventions

### 9.1 Standard Response Envelope

```json
{
  "status": "success",
  "data": { ... },
  "meta": { "count": 120, "page": 1, "page_size": 20 }
}
```

Error response:
```json
{
  "status": "error",
  "code": "CASE_NOT_FOUND",
  "message": "The requested case does not exist or you do not have permission to view it.",
  "field_errors": {}
}
```

### 9.2 Versioning

All endpoints prefixed `/api/v1/`. Breaking changes increment to `/api/v2/`.

### 9.3 Filtering Convention

DRF `DjangoFilterBackend` powers all list endpoints:

```
GET /api/v1/cases/?status=active&type=gbv&zone=kaptembwo&search=eviction&ordering=-created_at
```

---

## 10. Environment Variables

### Django (`.env`)

```env
SECRET_KEY=
DEBUG=False
ALLOWED_HOSTS=hakiyetu.or.ke,www.hakiyetu.or.ke
DATABASE_URL=postgresql://user:pass@db:5432/hakiyetu_db
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1

AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=hakiyetu-media

SENDGRID_API_KEY=
AFRICASTALKING_API_KEY=
AFRICASTALKING_SENDER_ID=HakiYetu

SENTRY_DSN=
FRONTEND_URL=https://hakiyetu.or.ke
CORS_ALLOWED_ORIGINS=https://hakiyetu.or.ke

ENCRYPTION_KEY=         # Fernet key for django-encrypted-fields
```

### Vue (`frontend/.env`)

```env
VITE_API_BASE_URL=https://api.hakiyetu.or.ke/api/v1
VITE_MAPS_TILE_URL=https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
VITE_SENTRY_DSN=
VITE_ENV=production
```

---

## 11. Docker Compose (Development)

```yaml
# docker-compose.yml

services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: hakiyetu_db
      POSTGRES_USER: hakiyetu
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    command: redis-server --save 60 1

  backend:
    build: ./backend
    command: gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
    volumes:
      - ./backend:/app
      - media_files:/app/media
    env_file: ./backend/.env
    depends_on: [db, redis]

  celery:
    build: ./backend
    command: celery -A config worker -l info -Q default,notifications,reports
    env_file: ./backend/.env
    depends_on: [db, redis]

  celery-beat:
    build: ./backend
    command: celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    env_file: ./backend/.env
    depends_on: [db, redis]

  frontend:
    build: ./frontend
    command: npm run dev -- --host
    volumes:
      - ./frontend:/app
      - /app/node_modules
    ports:
      - "5173:5173"

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx/dev.conf:/etc/nginx/conf.d/default.conf
      - media_files:/media
    depends_on: [backend, frontend]

volumes:
  postgres_data:
  media_files:
```

---

## 12. Testing Strategy

### Django Tests

| Layer | Framework | Coverage target |
|---|---|---|
| Unit (models, utils) | `pytest-django` | 90% |
| API endpoints | DRF `APITestCase` | All endpoints |
| Permissions | Custom test matrix | All role×endpoint combos |
| Celery tasks | `pytest` + `celery[pytest]` | Core task logic |

### Vue Tests

| Layer | Framework | Coverage target |
|---|---|---|
| Component unit | Vitest + Vue Test Utils | Core components |
| Store logic | Vitest | All actions/getters |
| API service mocking | MSW (Mock Service Worker) | All service functions |
| E2E critical paths | Playwright | Intake form, login, dashboard |

### Critical E2E Paths

1. Anonymous intake → receive tracking token → track case status
2. Register → verify email → login → MFA → submit case → receive SMS confirmation
3. Case officer: login → view case queue → add update → make referral
4. Field officer: login → submit field report → dashboard reflects new data
5. Quick exit button: clears session and redirects correctly

---

## 13. Deployment & CI/CD

### GitHub Actions Pipeline

```yaml
on: [push, pull_request]

jobs:
  backend-test:
    runs-on: ubuntu-latest
    services: { postgres, redis }
    steps: [checkout, setup-python, install-deps, run-migrations, pytest]

  frontend-test:
    runs-on: ubuntu-latest
    steps: [checkout, setup-node, npm-ci, vitest, playwright]

  build-and-push:
    needs: [backend-test, frontend-test]
    if: github.ref == 'refs/heads/main'
    steps: [docker-build-backend, docker-build-frontend, push-to-registry]

  deploy:
    needs: build-and-push
    steps: [kubectl-apply, wait-for-rollout, run-smoke-tests]
```

### Production Kubernetes Resources

- `Deployment` for Django (3 replicas, rolling update)
- `Deployment` for Celery workers (2 replicas)
- `CronJob` for Celery beat
- `Deployment` for Nginx serving Vue SPA static build
- `PersistentVolumeClaim` for media files
- `HorizontalPodAutoscaler` on Django deployment (CPU threshold 70%)
- Secrets managed via Kubernetes `Secret` objects sourced from Vault

---

## 14. Accessibility & Performance

### Accessibility

- WCAG 2.1 AA compliance target
- All form inputs have associated `<label>` and ARIA descriptions
- Modal dialogs implement focus trap (`aria-modal`, `role="dialog"`)
- Colour contrast ratios ≥ 4.5:1 for body text
- Quick Exit button has `aria-label="Leave this website quickly"`
- Skip-to-main-content link on every page
- All images have meaningful `alt` attributes

### Performance Targets

| Metric | Target |
|---|---|
| Lighthouse Performance | ≥ 85 |
| First Contentful Paint | < 1.8s |
| Largest Contentful Paint | < 2.5s |
| Time to Interactive | < 3.5s |
| Django API p95 response time | < 300ms |

Optimisation methods: Vite code splitting by route, image optimisation via Cloudflare Images, Django query optimisation (`select_related`, `prefetch_related`), Redis caching of resource and impact data (TTL 15 min).

---

## 15. Roadmap

| Phase | Timeline | Scope |
|---|---|---|
| Phase 1 - Foundation | Months 1–3 | Auth, public pages, resource library, emergency page |
| Phase 2 - Intake | Months 3–5 | Case intake (authenticated + anonymous), referral map |
| Phase 3 - Dashboard | Months 5–7 | Case management, field reports, notifications |
| Phase 4 - Impact | Months 7–9 | Impact dashboards, donor reports, Celery automation |
| Phase 5 - Hardening | Months 9–12 | Security audit, DPIA, WCAG audit, load testing, USSD integration |

---

*Specification maintained by: Haki Yetu Technical Team*
*Last updated: June 2026*
*Stack: Django 5 · Django REST Framework 3 · Vue 3 · Pinia · Vite 5*
