# Haki Yetu - Security & Compliance

> Kenya Data Protection Act 2019 alignment, plus the international safeguarding standards referenced in the project spec.
> Last reviewed: June 2026.

---

## 1. Compliance scope

Haki Yetu processes:

- **Personal data** of survivors, field officers, paralegals, donors, partner organisation staff, and the general public
- **Sensitive personal data** under the Act - including health, GBV case details, and information about children
- **Pseudonymous data** for anonymous case reporters (one-way SHA-256 token)

Applicable law: **Kenya Data Protection Act, 2019**, plus the **Sexual Offences Act** (GBV reporting), the **Protection Against Domestic Violence Act 2015**, and the **Children Act**.

---

## 2. Data classification

| Class | Examples | Storage | Retention | Disposal |
| --- | --- | --- | --- | --- |
| Public | Resource articles, public events, organisation names | Postgres + cached on edge | Indefinite | None |
| Internal | Case type / status metadata, aggregate reports | Postgres | Indefinite | Anonymise aggregations on request |
| Personal - survivor | Name, phone, email, address, case description | Postgres (PII columns flagged for encryption) | 7 years from case closure | Soft-delete + anonymise on `DELETE /auth/me/` |
| Personal - staff | Email, phone, last_login_ip, mfa_secret | Postgres | Term + 7 years | Soft-delete + anonymise on account closure |
| Sensitive - case data | GBV narratives, safety flags, document uploads | Postgres + S3, `is_sensitive=True` | 7 years from case closure | Soft-delete on case erase; hard-delete media after retention window |
| Pseudonymous | Anonymous tracking tokens | Postgres (SHA-256 hash only) | 90 days | Purged by `purge_anonymous_sessions` Celery task |
| Audit | Every authenticated action | Postgres, append-only | Permanent | Never (append-only) |

---

## 3. Authentication & session security

| Control | Implementation |
| --- | --- |
| Password hashing | Django default PBKDF2 with SHA-256 (configurable to Argon2 in production) |
| Password policy | 10+ characters, validated via `django.contrib.auth.password_validation` |
| JWT access token | 30 min lifetime, signed HS256 |
| Refresh token | 7 days, rotation enabled, blacklist on rotation |
| MFA | TOTP (RFC 6238) via `pyotp`, QR enrolment through `qrcode` |
| Account lockout | 5 failed attempts → 15-minute lockout (`User.record_failed_login`) |
| Cookie attributes | `HttpOnly`, `Secure`, `SameSite=Strict` in production |
| Suspicious login | `last_login_ip` recorded; production deployment can layer IP-allowlist / geo-fencing |

The frontend axios interceptor (`services/api.js`) handles 401 by refreshing the access token once and replaying the original request. Concurrent 401s share the same in-flight refresh.

---

## 4. Authorisation model

8 roles per spec Section 3.2, enforced through:

- Custom DRF permission classes in `core/permissions.py` (e.g. `IsCaseOfficerOrAbove`)
- Queryset scoping in `CaseQuerySet.for_user(user)` so a case officer's list query is filtered to their zone + assignments
- Object-level `IsOwnerOrSuperAdmin` for resources owned by individual users
- Router-level `meta.roles` checks in the Vue Router guards

A user with `case_officer` role in **Kaptembwo** cannot read or modify cases assigned to a paralegal in **Mwariki**. Superadmin is the only role with cross-zone visibility.

---

## 5. Anonymous reporter flow

The spec requires a way to file and track a case without creating an account. We implement this as:

1. `POST /api/v1/auth/anonymous-session/` issues a 32-byte URL-safe token and stores only `sha256(token)` plus a 90-day expiry. The plaintext token is returned exactly once.
2. `POST /api/v1/cases/anonymous/` accepts the case payload with `X-Anonymous-Token: <token>` and stores the case with `survivor=None`, `is_anonymous=True`, `tracking_token_hash=sha256(<new_token>)`. The plaintext tracking token is returned in the response - the survivor is told to save it.
3. `GET /api/v1/cases/anonymous/<token>/` resolves the case by `tracking_token_hash` and returns only safe-to-share fields (no PII). This endpoint is throttled to 10 requests/hour per IP.

Tokens are never stored in plaintext, never logged, and never sent in emails. The 90-day TTL means a survivor who never returns to check status has their session automatically purged.

---

## 6. Append-only audit log

`apps.accounts.models.AuditLog`:

- `save()` is overridden to refuse updates to existing rows
- `delete()` is overridden to do nothing
- Django admin is configured with `has_add_permission = False`, `has_change_permission = False`, `has_delete_permission = False`

Every authenticated action emits an audit entry through `core.audit.set_request` (thread-local) + a small `_audit()` helper in each app's views. Document downloads are logged (`case.document.download`), role changes (`user.role.change`), case lifecycle changes (`case.escalate`, `case.close`), and the right-to-erasure (`user.erased`).

---

## 7. Right to erasure

`DELETE /api/v1/auth/me/` performs:

```python
u.is_active = False
u.full_name = ""
u.phone = ""
u.email = f"deleted-{u.id}@anonymised.local"
u.set_unusable_password()
u.save()
```

The user can no longer log in. Their cases, where they were the reporter, are soft-deleted via `Case.delete()` which sets `is_deleted=True, deleted_at=now()`. The audit log retains the fact that an erasure happened (no PII, just the action).

Production environments should run a periodic hard-delete pass to remove soft-deleted rows after the data-retention window - this is not in the demo seed but is documented in the spec.

---

## 8. Data retention

| Data | Retention | Source |
| --- | --- | --- |
| Cases (full record) | 7 years from closure | `DATA_RETENTION_DAYS_CASE = 2555` |
| Anonymous sessions | 90 days | `ANONYMOUS_SESSION_TTL_DAYS = 90`, purged by `apps.cases.tasks.purge_anonymous_sessions` |
| Notifications | 1 year (configurable) | `Notification.created_at` (TTL not yet enforced; recommend `cron` cleanup) |
| Audit log | Permanent | Append-only by design |
| PageView / Event | 13 months | Recommend a `cron` aggregation job + `DELETE WHERE created_at < now() - interval '13 months'` |

---

## 9. Infrastructure security

| Layer | Control |
| --- | --- |
| Edge | Cloudflare WAF (OWASP ruleset), DDoS, bot management |
| TLS | Cloudflare → Nginx (TLS 1.2+), HSTS preload |
| App | `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS=31536000`, `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS=DENY` |
| Cookies | `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `SameSite=Strict` |
| CORS | `CORS_ALLOWED_ORIGINS` restricted to production frontend domain (env) |
| Rate limit | DRF throttles: 60/min anon, 300/min user, 10/hr for intake |
| File downloads | Signed S3 presigned URLs, 15-min expiry, audit-logged |
| Process isolation | Gunicorn 3 workers, Celery 2 workers + 1 beat, separate DB role per service |

---

## 10. Safeguarding controls (Section 6.4)

- **Case data isolation** - case-level read/write is enforced in the queryset layer; the case detail endpoint returns 404 for out-of-scope cases
- **Field officer scope** - `for_user` filters to their settlement zone
- **Anonymous token protection** - SHA-256 at rest, never logged, never in URLs (passed in headers only)
- **Audit log download tracking** - every case document download is logged with user, IP, and UA
- **No PII in error messages** - DRF error envelope exposes only field keys, not values

---

## 11. Threat model summary

| Threat | Mitigation |
| --- | --- |
| Brute-force login | 5-strike lockout + JWT throttling |
| Token theft (XSS) | `HttpOnly` cookies; `Content-Security-Policy` recommended in production |
| Token theft (CSRF) | `SameSite=Strict`, DRF CSRF on session-authenticated requests |
| SQL injection | Django ORM only; no raw SQL in the app |
| File upload abuse | Allow-list of extensions, 10 MB cap, `is_sensitive=True` default |
| Enumeration via password reset | Always-200 response |
| Compromised staff account | Mandatory MFA, audit log, role-scoped queries |
| Data breach notification | Audit-log timestamps + `last_login_ip` enable reconstruction |
| Insider abuse | Append-only audit log, role separation, soft-delete + audit on every change |

---

## 12. Production hardening checklist

Before going live:

- [ ] Generate a real `SECRET_KEY` and store in your secret manager (Vault / AWS Secrets Manager)
- [ ] Generate a real `ENCRYPTION_KEY` (Fernet) and store securely
- [ ] Set `DEBUG=False`, `ALLOWED_HOSTS` to your real domain(s)
- [ ] Configure Sentry (`SENTRY_DSN`)
- [ ] Configure SendGrid (`SENDGRID_API_KEY`) or your SMTP provider
- [ ] Configure Africa's Talking (`AFRICASTALKING_API_KEY`, `AFRICASTALKING_SENDER_ID`)
- [ ] Configure S3 / R2 (`AWS_*` or `STORAGES` overrides)
- [ ] Run a real HTTPS-terminating reverse proxy in front of Gunicorn
- [ ] Set up database backups (daily `pg_dump` to S3)
- [ ] Configure log shipping to your aggregator
- [ ] Run a security review and DPIA
- [ ] Sign a Data Processing Agreement with each partner organisation that receives referrals

---

## 13. Incident response

In the event of a suspected breach:

1. **Contain** - rotate `SECRET_KEY`, invalidate all JWT refresh tokens, force password reset for affected users
2. **Assess** - query `AuditLog` for the affected time window to identify the scope
3. **Notify** - Kenya Data Protection Act requires notification to the **Office of the Data Protection Commissioner** within 72 hours of becoming aware of a breach affecting data subjects in Kenya, and to affected data subjects "without undue delay"
4. **Document** - record the timeline in the audit log (`action='security.incident'`) for future reference
5. **Review** - update threat model and add detection for the specific vector
