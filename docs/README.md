# Haki Yetu — Documentation

Everything you need to develop, deploy, secure, and contribute to the Haki Yetu platform.

| Document | Audience | What's in it |
| --- | --- | --- |
| [`README.md`](../README.md) | Everyone | Quick start, demo accounts, stack overview |
| [`ARCHITECTURE.md`](./ARCHITECTURE.md) | Engineers, security reviewers | System overview, backend/frontend layout, data model, design decisions |
| [`API_REFERENCE.md`](./API_REFERENCE.md) | Frontend devs, integrators | Every endpoint, request/response shapes, error codes |
| [`DEPLOYMENT.md`](./DEPLOYMENT.md) | DevOps, SREs | Local dev, production hardening, Kubernetes, CI/CD, backups, rollback |
| [`SECURITY.md`](./SECURITY.md) | Security, compliance, legal | Threat model, Kenya DPA 2019 alignment, safeguarding, incident response |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | Contributors | Branching, testing, i18n, accessibility checklist, working with sensitive data |
| [`CHANGELOG.md`](../CHANGELOG.md) | Everyone | Release notes per version |
| [`spec.md`](../spec.md) | Everyone | The original June 2026 specification |

---

## Quick links by task

### "I just want to run it locally"
→ `README.md` § Quick start

### "I need to integrate with the API"
→ `API_REFERENCE.md`

### "I'm deploying to production"
→ `DEPLOYMENT.md` → §3 Pre-production checklist, §5 Backend deployment, §6 Frontend deployment

### "I need to understand the data model"
→ `ARCHITECTURE.md` §4 Data model

### "I'm writing a security review"
→ `SECURITY.md`

### "I want to add a feature"
→ `CONTRIBUTING.md` → § Project conventions, § Branching & commits, § Testing

### "I found a bug"
→ `CONTRIBUTING.md` → § Filing issues

### "I found a security issue"
→ `SECURITY.md` → §13 Incident response (do **not** file a public issue)
