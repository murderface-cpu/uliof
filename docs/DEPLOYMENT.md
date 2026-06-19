# Haki Yetu — Deployment Guide

> From local development to production on Kubernetes, with concrete commands for each environment.

---

## 1. Environments

| Environment | Settings | Database | Cache | Public URL |
| --- | --- | --- | --- | --- |
| Local dev (SQLite) | `config.settings.development` | SQLite at `backend/db.sqlite3` | Locmem | `http://127.0.0.1:8000` |
| Local dev (Docker) | `config.settings.production` (env-overridden) | Postgres 16 (container) | Redis 7 (container) | `http://127.0.0.1` |
| Staging | `config.settings.production` | Managed Postgres | Managed Redis | `https://staging.hakiyetu.org` |
| Production | `config.settings.production` | Managed Postgres (multi-AZ) | Managed Redis cluster | `https://hakiyetu.org` |

---

## 2. Local development — quick path

### 2a. SQLite (fastest start, no Docker)

```bash
git clone <repo> hakiyetu && cd hakiyetu
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Windows
# or: source .venv/bin/activate                          # macOS / Linux
pip install -r requirements/development.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo --flush
python manage.py runserver
```

In a second terminal:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open:
- SPA — `http://127.0.0.1:5173`
- API — `http://127.0.0.1:8000`
- Admin — `http://127.0.0.1:8000/admin/` (login: `admin@hakiyetu.org` / `Demo!Pass2026`)
- Swagger — `http://127.0.0.1:8000/api/docs/`

### 2b. Full stack with Docker Compose

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

This brings up Postgres, Redis, Django+Gunicorn, Celery worker, Celery beat, and the Vue SPA behind Nginx on port 80.

---

## 3. Pre-production checklist

Before deploying anywhere, you need:

- [ ] **Domain** registered and DNS pointing to your load balancer
- [ ] **TLS** certificate (Let's Encrypt / Cloudflare / your CA)
- [ ] **PostgreSQL 16** with a dedicated user `hakiyetu` owning `hakiyetu_db`
- [ ] **Redis 7** with auth enabled (`requirepass`)
- [ ] **Object storage** (S3 / R2) with a bucket for media
- [ ] **SMTP** credentials (SendGrid / Mailgun / SES)
- [ ] **Sentry** project + DSN
- [ ] **Secret manager** (Vault / AWS Secrets Manager / Doppler) holding all the values that currently sit in `backend/.env.example`

---

## 4. Environment variables

Backend (`backend/.env`):

```env
# Django
SECRET_KEY=<generated — see "generate" below>
DEBUG=False
ALLOWED_HOSTS=hakiyetu.org,www.hakiyetu.org,api.hakiyetu.org

# Database
DATABASE_URL=postgresql://hakiyetu:<password>@db.internal:5432/hakiyetu_db

# Redis
REDIS_URL=redis://:<password>@redis.internal:6379/0
CELERY_BROKER_URL=redis://:<password>@redis.internal:6379/1

# S3 / R2
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_STORAGE_BUCKET_NAME=hakiyetu-media
AWS_S3_REGION_NAME=af-south-1
AWS_S3_ENDPOINT_URL=https://<account>.r2.cloudflarestorage.com    # for R2

# Email
EMAIL_HOST=smtp.sendgrid.net
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=<sendgrid-api-key>
DEFAULT_FROM_EMAIL=no-reply@hakiyetu.org

# SMS / USSD
AFRICASTALKING_API_KEY=...
AFRICASTALKING_SENDER_ID=HakiYetu

# Monitoring
SENTRY_DSN=https://...@sentry.io/...

# URLs
FRONTEND_URL=https://hakiyetu.org
CORS_ALLOWED_ORIGINS=https://hakiyetu.org,https://www.hakiyetu.org

# Encryption
ENCRYPTION_KEY=<generated — see below>
```

Generate secrets:

```bash
# Django SECRET_KEY (50+ random chars)
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Fernet ENCRYPTION_KEY (for django-encrypted-fields / future PII encryption)
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Django DB password
openssl rand -base64 32
```

Frontend (`frontend/.env`):

```env
VITE_API_BASE_URL=https://api.hakiyetu.org/api/v1
VITE_MAPS_TILE_URL=https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
VITE_SENTRY_DSN=https://...@sentry.io/...
VITE_ENV=production
VITE_FRONTEND_URL=https://hakiyetu.org
```

---

## 5. Backend deployment

### 5a. Docker (recommended for any host)

```bash
# Build
docker build -t hakiyetu-backend:latest ./backend

# Run
docker run -d --name hakiyetu-backend \
  --env-file ./backend/.env \
  -v /var/hakiyetu/media:/app/media \
  -p 8000:8000 \
  hakiyetu-backend:latest \
  gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

For the worker:

```bash
docker run -d --name hakiyetu-celery \
  --env-file ./backend/.env \
  hakiyetu-backend:latest \
  celery -A config worker -l info -Q default,notifications,reports

docker run -d --name hakiyetu-celery-beat \
  --env-file ./backend/.env \
  hakiyetu-backend:latest \
  celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

### 5b. Kubernetes

The spec calls for 3 Django replicas, 2 Celery workers, 1 Celery beat CronJob, HPA on CPU 70%, and a PersistentVolumeClaim for media. Skeleton manifests:

```yaml
# k8s/backend.yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: hakiyetu-backend }
spec:
  replicas: 3
  selector: { matchLabels: { app: hakiyetu-backend } }
  template:
    metadata: { labels: { app: hakiyetu-backend } }
    spec:
      containers:
      - name: backend
        image: <your-registry>/hakiyetu-backend:latest
        envFrom: [{ secretRef: { name: hakiyetu-secrets } }]
        ports: [{ containerPort: 8000 }]
        resources:
          requests: { cpu: 200m, memory: 256Mi }
          limits:   { cpu: 1,    memory: 1Gi   }
        readinessProbe:
          httpGet: { path: /health/, port: 8000 }
          periodSeconds: 10
        livenessProbe:
          httpGet: { path: /health/, port: 8000 }
          periodSeconds: 30
---
apiVersion: v1
kind: Service
metadata: { name: hakiyetu-backend }
spec:
  selector: { app: hakiyetu-backend }
  ports: [{ port: 8000, targetPort: 8000 }]
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: { name: hakiyetu-backend-hpa }
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: hakiyetu-backend }
  minReplicas: 3
  maxReplicas: 12
  metrics:
  - type: Resource
    resource: { name: cpu, target: { type: Utilization, averageUtilization: 70 } }
---
apiVersion: batch/v1
kind: CronJob
metadata: { name: hakiyetu-celery-beat }
spec:
  schedule: "* * * * *"   # beat runs every minute; scheduled tasks define their own cadence
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: beat
            image: <your-registry>/hakiyetu-backend:latest
            command: ["celery", "-A", "config", "beat", "-l", "info",
                      "--scheduler", "django_celery_beat.schedulers:DatabaseScheduler"]
            envFrom: [{ secretRef: { name: hakiyetu-secrets } }]
          restartPolicy: OnFailure
```

Apply secrets from your vault:

```bash
kubectl create secret generic hakiyetu-secrets \
  --from-literal=SECRET_KEY=$SECRET_KEY \
  --from-literal=DB_PASSWORD=$DB_PASSWORD \
  --from-literal=SENDGRID_API_KEY=$SENDGRID_API_KEY \
  # … etc
```

Run migrations once after first deploy:

```bash
kubectl run migrate --rm -it --restart=Never \
  --image=<your-registry>/hakiyetu-backend:latest \
  --env-from=secret/hakiyetu-secrets \
  -- python manage.py migrate
```

---

## 6. Frontend deployment

### 6a. Static build (any CDN)

```bash
cd frontend
npm ci
npm run build
# Output is in frontend/dist
```

Upload `dist/` to your CDN (Cloudflare Pages, S3+CloudFront, Netlify, Vercel, etc.). Configure the CDN to:

- Serve `index.html` for any non-asset path (SPA fallback)
- Set `Cache-Control: public, max-age=604800, immutable` on hashed assets in `/assets/`
- Set `Cache-Control: no-cache` on `index.html`
- Proxy `/api/*` to your backend

### 6b. Docker + Nginx (single image)

The `frontend/Dockerfile` produces an Nginx image that serves the SPA and reverse-proxies `/api`, `/admin`, `/media`, and `/static` to the backend. Run it with `docker compose up` or as a sidecar in Kubernetes.

---

## 7. Database migrations

```bash
# Generate a migration after a model change
python manage.py makemigrations

# Apply
python manage.py migrate

# In production, ALWAYS run migrate as a one-shot before rolling out new pods
kubectl apply -f k8s/migration-job.yaml
```

Never edit a migration after it has been applied to a shared environment. Add a new one.

---

## 8. CI/CD with GitHub Actions (skeleton per spec §13)

`.github/workflows/ci.yml`:

```yaml
name: CI
on: [push, pull_request]

jobs:
  backend-test:
    runs-on: ubuntu-latest
    services:
      postgres: { image: postgres:16-alpine, env: { POSTGRES_DB: hakiyetu_test, POSTGRES_USER: hakiyetu, POSTGRES_PASSWORD: test }, ports: ["5432:5432"], options: --health-cmd pg_isready --health-interval 5s }
      redis:    { image: redis:7-alpine, ports: ["6379:6379"] }
    env: { DATABASE_URL: postgresql://hakiyetu:test@localhost:5432/hakiyetu_test, REDIS_URL: redis://localhost:6379/0, SECRET_KEY: ci-secret, DJANGO_SETTINGS_MODULE: config.settings.test }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -r backend/requirements/development.txt
      - working-directory: backend
      - run: pytest --cov=apps --cov=core

  frontend-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - working-directory: frontend
      - run: npm ci
      - run: npm run build
      - run: npm test
```

The spec also calls for `build-and-push` (Docker images on `main`) and `deploy` (apply k8s manifests, wait for rollout, smoke tests). Those steps depend on your registry and cluster; adapt the workflow accordingly.

---

## 9. Smoke tests

After every deploy, run:

```bash
# Health
curl -fsS https://hakiyetu.org/health/ | jq

# API landing
curl -fsS https://api.hakiyetu.org/ | jq

# Login
curl -fsS -X POST https://api.hakiyetu.org/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@hakiyetu.org","password":"..."}' | jq -r '.data.tokens.access'

# Frontend
curl -fsS https://hakiyetu.org/ | head -20
```

A 200 with the expected JSON shape confirms the full chain: edge → nginx → gunicorn → Django → DB.

---

## 10. Backups

| What | How | Frequency | Retention |
| --- | --- | --- | --- |
| Postgres | `pg_dump --format=custom` to S3 | Daily, 04:00 EAT | 30 daily, 12 monthly, 7 yearly |
| Media (S3) | S3 versioning + lifecycle rule | Continuous | Object lifecycle policy |
| Audit log | Postgres replica + cold storage dump | Daily | Permanent |

The audit log is the most critical dataset for forensic purposes. Treat it as immutable; use S3 Object Lock for the cold storage bucket if your jurisdiction requires non-repudiation.

---

## 11. Scaling playbook

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `502 Bad Gateway` | Gunicorn workers stuck or OOM | Check `/health/`, restart pods, raise memory limits |
| Slow API responses | DB pool exhausted | Check active connections; consider PgBouncer; add read replica |
| Long Celery queues | Workers overwhelmed | Scale worker deployment; check `purge_anonymous_sessions` isn't failing |
| 503 from Cloudflare | Edge is healthy; check origin | Inspect Nginx / Gunicorn logs |
| Memory growth on backend pods | Possible leak | Restart pods; profile with django-silk |

---

## 12. Rollback

1. **Frontend** — CDN rollback to previous hash; immediate
2. **Backend** — `kubectl rollout undo deployment/hakiyetu-backend`; the old image runs in seconds. If a migration is the cause, run a forward-fix migration instead — never edit a deployed migration
3. **Database** — restore from the most recent `pg_dump` (always test the restore on staging first)
4. **Celery beat** — beat is stateless; old + new versions coordinate via `django_celery_beat` rows. Beating twice for a few minutes is safe; missing a beat slot is not

Always capture the version you're rolling back **from** — the audit log will already record who triggered the rollback, but make the version explicit in the incident ticket.
