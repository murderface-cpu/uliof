# Contributing to Haki Yetu

> Thanks for your interest in making this platform better. This document covers how to get set up, how to file bugs, and how to send pull requests.

---

## Code of conduct

We are committed to providing a welcoming and inclusive experience for everyone, regardless of gender, gender identity, sexual orientation, disability, ethnicity, age, religion, or nationality.

The platform itself serves survivors of gender-based violence. Please be especially thoughtful about:

- **Trauma-informed language** - avoid sensationalist framing; never use case data for entertainment
- **Privacy** - never log, print, or commit PII, even in tests
- **Imagery** - use the supplied neutral illustrations; do not upload photos of real survivors

---

## Development setup

```bash
git clone <repo> hakiyetu && cd hakiyetu

# Backend
cd backend
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements/development.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo --flush
python manage.py runserver

# Frontend (in a second terminal)
cd ../frontend
cp .env.example .env
npm install
npm run dev
```

You should now have:
- SPA at `http://127.0.0.1:5173`
- API at `http://127.0.0.1:8000`
- Admin login: `admin@hakiyetu.org` / `Demo!Pass2026`

---

## Project conventions

### Python / Django

- **Python 3.11+**; follow PEP 8
- **Django apps** are vertical slices - keep models, serializers, views, urls, admin, and tasks in the same `apps/<name>/` directory
- **Cross-cutting** code goes in `core/`
- **Settings** are split per environment - never check production secrets into `base.py`
- **Migrations** - always commit migrations; never edit a deployed migration
- **Soft-delete** - use `core.models.SoftDeleteModel` for any data subject to the right-to-erasure
- **Audit** - emit an `AuditLog` entry on every state change

### TypeScript / Vue

- **Vue 3 Composition API** with `<script setup>` - no Options API
- **Tailwind** utility classes for styling; brand tokens are defined in `tailwind.config.js`
- **Pinia** for shared state; **composables** for component-local logic
- **i18n** - every user-facing string must live in `src/i18n/en.json` and `src/i18n/sw.json`. Never hard-code English text in templates
- **Accessibility** - every interactive element must be reachable by keyboard and have a meaningful `aria-label`
- **No `any`** in TypeScript code; if you really need it, justify in a comment

### File layout

```
backend/apps/<app>/
├── __init__.py
├── apps.py             # AppConfig
├── models.py
├── serializers.py
├── views.py
├── urls.py
├── admin.py
├── tasks.py            # Celery tasks (if any)
├── permissions.py      # custom DRF permissions (if any)
├── tests/              # unit + integration tests
│   ├── test_models.py
│   ├── test_views.py
│   └── test_tasks.py
└── migrations/
```

---

## Branching & commits

- Branch from `main`: `git checkout -b feat/<short-name>` or `fix/<short-name>`
- Write descriptive commit messages: `git commit -m "feat(cases): add urgency flag to case list view"`
- Reference the spec section when relevant: `git commit -m "fix(security): hash anonymous tracking tokens per spec §6.4"`
- Keep commits small and focused; one logical change per commit

Conventional Commits are encouraged:

| Prefix | Use for |
| --- | --- |
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `refactor:` | No behaviour change |
| `test:` | Adding or fixing tests |
| `chore:` | Build, CI, dependencies |
| `i18n:` | Translations |

---

## Testing

### Backend

```bash
cd backend
pytest                        # all tests
pytest apps/cases             # one app
pytest -k "test_anonymous"    # by name
pytest --cov=apps --cov=core  # with coverage
```

Conventions:
- Use `pytest` and `pytest-django` (configured in `requirements/development.txt`)
- Test classes use the `APITestCase` pattern for endpoints and direct `pytest` functions for models/utils
- Use the `settings.test` config (in-memory SQLite, eager Celery) - see `pytest.ini` / `pyproject.toml`
- Every Celery task must have a corresponding test
- Every new permission class must be tested with a matrix of role × endpoint

### Frontend

```bash
cd frontend
npm test              # vitest
npm run test:watch    # watch mode
```

Conventions:
- Component tests use `@vue/test-utils`
- Pinia stores are tested by creating a fresh store in each test
- API service tests use MSW (Mock Service Worker) - already in devDeps
- E2E tests live in `e2e/` and use Playwright

### Critical E2E paths (per spec §12)

1. Anonymous intake → receive tracking token → track case status
2. Register → verify email → login → MFA → submit case → receive SMS confirmation
3. Case officer: login → view case queue → add update → make referral
4. Field officer: login → submit field report → dashboard reflects new data
5. Quick exit button: clears session and redirects correctly

---

## Filing issues

Use the GitHub issue templates. For bugs, include:

1. What happened
2. What you expected
3. Steps to reproduce
4. Environment (browser, OS, backend version)
5. Any relevant log output or screenshots

For feature requests, link to the spec section if applicable and describe the user story.

For **security issues**, **do not** file a public issue. Email `security@hakiyetu.org` (or whatever address the project maintainers use) directly. See `SECURITY.md` for the full disclosure process.

---

## Pull request process

1. Open an issue first if the change is non-trivial (more than ~50 lines or any architectural decision)
2. Fork the repo and create a branch from `main`
3. Make your changes; keep commits small and the diff focused
4. Update tests - a feature without tests is not done
5. Update `docs/ARCHITECTURE.md` if you changed a structural decision
6. Update `docs/API_REFERENCE.md` if you added or changed an endpoint
7. Update `frontend/src/i18n/en.json` and `sw.json` for any new user-facing strings
8. Run the test suite locally; make sure CI is green
9. Request a review from at least one maintainer
10. Squash-merge once approved

### Review checklist (for reviewers)

- [ ] Behaviour matches the spec
- [ ] Tests cover the new code path
- [ ] No PII in tests, logs, or fixtures
- [ ] i18n strings added in both `en` and `sw`
- [ ] No new Tailwind raw colors - only brand tokens
- [ ] Audit log entry emitted for state changes
- [ ] No regressions in the existing test suite

---

## Accessibility checklist

Before merging a UI change, confirm:

- [ ] Every interactive element is keyboard-reachable (Tab order is sensible)
- [ ] Every input has an associated `<label>` (visually hidden is OK)
- [ ] Colour contrast ≥ 4.5:1 for body text, ≥ 3:1 for large text
- [ ] Modals trap focus and close on Escape
- [ ] Live regions (`role="status"`, `aria-live`) for async updates
- [ ] Forms report errors next to the field, not just in a toast

---

## Internationalisation

When adding a user-facing string:

1. Add the English version to `frontend/src/i18n/en.json` under the appropriate namespace
2. Add the Swahili version to `frontend/src/i18n/sw.json` in the **same** namespace
3. Use the key in your template: `{{ $t('namespace.key') }}`
4. Use placeholders for variable data: `{{ $t('dashboard.welcome', { name: user.name }) }}`

When in doubt about a Swahili translation, leave a comment in the JSON for the Swahili-speaking maintainer to review.

---

## Working with sensitive data

Even in development:

- **Never commit real PII.** The `seed_demo` command creates synthetic data only.
- **Never log case descriptions or survivor PII.** If you need to debug, log only the case number (e.g. `HY-2026-ABC123`).
- **Use the anonymous flow for testing** the survivor-facing paths. The demo anonymous session endpoint exists for exactly this.
- **Document uploads in tests** should be small synthetic files; the real `media/` directory is gitignored.

---

## Release process

1. Bump version in `backend/apps/accounts/__init__.py` and `frontend/package.json`
2. Update `CHANGELOG.md` with the new version's highlights
3. Tag: `git tag -a v1.2.0 -m "v1.2.0 - add M2A receiver for referral webhooks"`
4. Push: `git push origin main --tags`
5. CI builds and pushes Docker images with the tag
6. CD deploys to staging, runs smoke tests, then to production

---

## License

By contributing, you agree that your contributions will be licensed under the project's existing license.
