# Full project audit

Date: 2026-12-07. Scope: the whole repository - backend, frontend, data providers,
security, tests, CI, infrastructure, native code, AI, docs and product.

Reference standards used: OWASP Top 10 **2025** (current edition, verified live at
owasp.org), WCAG 2.2 AA, Django 5.2 LTS notes, the Next.js 16 documentation bundled
with the installed package. Open-ended web research was limited (the web-search
integration in this environment was unavailable); items marked *verify* must be
re-checked against current upstream docs before acting.

Grades: A = strong, B = solid with gaps, C = needs work, D = missing/risky.

## Scorecard

| Area | Grade | One-liner |
|---|---|---|
| Architecture | A- | Clean modular monolith; 13 domain apps, clear boundaries |
| Data honesty | A | Freshness/state taxonomy is a real differentiator |
| Backend code | B+ | Good structure; a few auth/permission rough edges fixed this week |
| Frontend | B- | Works on Next 16/React 19; design system half-migrated |
| Security | B | Good defaults, no CSP/TLS, leaked keys in history |
| Testing | C+ | 17 backend + 5 frontend unit tests, 1 e2e spec, no coverage |
| CI/CD | B | 5 green jobs; no deploy, no e2e, no coverage gate |
| Infra / ops | C+ | Compose works; no TLS, no backups, no alerting wiring |
| Native C/C++ | B- | Bounds-checked, CI builds; no benchmarks, not hot-path |
| AI integration | B- | Grounded in city data; no quotas, streaming or trimming |
| Docs | A- | 11 documents; some drift (AI app missing from architecture) |
| Product completeness | B- | Core flows exist; password reset, MFA, email, GTFS import missing |

## 1. Critical / do first

1. **Rotate leaked API keys.** Groq, OpenRouter and Google keys were hardcoded in
   provider sources (now removed) but remain in public git history. Rotate them,
   and enable GitHub *secret scanning + push protection*. If a key was ever used
   in production, treat it as compromised.
2. **Production media is broken.** `config/urls.py` only serves `/media/` when
   `DEBUG=True`, while nginx proxies `/media/` to Django. Uploaded complaint
   attachments will 404 in any non-debug deployment. Serve media from nginx
   (shared volume) or a dedicated view, never via DEBUG.
3. **`NEXT_PUBLIC_API_BASE_URL` is baked at build time.** docker-compose sets it
   at runtime on the web container, but Next inlines `NEXT_PUBLIC_*` during
   `npm run build`. The shipped image falls back to `http://localhost:8000` -
   which points at the visitor's own machine in production. Pass it as a Docker
   build arg and rebuild on change.
4. **No TLS and no CSP.** nginx listens on :80 only and sets no
   `Content-Security-Policy`. Add HTTPS termination (Caddy/nginx+certbot),
   `upgrade-insecure-requests`, and a strict CSP (`default-src 'self'`,
   `img-src 'self' https://tile.openstreetmap.org data:`,
   `connect-src 'self'`, no `unsafe-eval`; `unsafe-inline` only where Next needs it -
   verify against Next 16 docs).
5. **Add a LICENSE.** The repository is public with no licence - legally
   "all rights reserved" by default. If you want reuse choose one (MIT/Apache-2.0
   for permissive, AGPL if you want modifications shared).

## 2. Security (OWASP Top 10 2025 mapping)

- **A01 Broken access control** - complaint API has object-level permissions and
  tests for "other citizen forbidden". MeView now requires auth (was 500).
  *Next:* add tests for every viewset's admin-only actions; check
  `IsAuthenticatedOrReadOnly` on admin routers.
- **A02 Security misconfiguration** - DEBUG must stay false in prod (already
  env-driven); `SECRET_KEY` has an insecure fallback - fail fast when DEBUG is
  false and no key is set. Add `SECURE_PROXY_SSL_HEADER` behind TLS.
- **A03 Supply chain** - add `pip-audit`/`npm audit` gates (already in CI),
  Dependabot grouping (currently dozens of PRs), Trivy image scanning, an SBOM
  artifact, and pin Docker base images by digest.
- **A04 Crypto** - Argon2 hashers configured; cookies HttpOnly/SameSite. Good.
- **A05 Injection** - ORM only, no raw SQL; React escapes by default; the only
  `dangerouslySetInnerHTML` is the static theme script. *Next:* validate AI
  prompt inputs and never treat model output as HTML.
- **A06 Insecure design** - AI endpoints have no per-user quota (cost abuse);
  add a scoped throttle (e.g. `ai: 20/day` per user) and a max message length.
- **A07 Auth failures** - sessions + CSRF good; no MFA, no email verification, no
  password reset. `email_verified_at` exists but is unused.
- **A08 Integrity** - response envelopes consistent; audit log covers
  mutations. Protect `main` with branch protection + required checks.
- **A09 Logging** - audit middleware + Prometheus. Add structured JSON logs and
  alert rules (see ops).
- **A10 SSRF** - the importer and provider adapters fetch URLs from config.
  Restrict the importer to http(s), block private ranges, cap response size.

## 3. Backend

Gaps and enhancements:

- **Password reset / email verification**: add Django's token flow + email backend
  (`django.core.mail.backends.console` in dev, SMTP via env in prod).
- **MFA** for administrators (django-otp / TOTP), tied to the existing role system.
- **Celery beat**: confirm tasks are scheduled in `config/celery.py`; add a
  `beat_schedule` for weather/air-quality sync and document cadences.
- **Caching**: Redis is optional - cache the public overview endpoints and city
  lists with short TTLs and explicit invalidation.
- **API versioning/pagination**: already paginated; add `page_size` caps
  (max 100) to prevent abuse.
- **Error envelope**: consistent; add machine-readable `code` everywhere.
- **Data retention**: define retention for raw provider payloads and audit logs.
- **Geospatial**: lat/lon are decimals; if proximity search grows, consider
  MySQL spatial columns (documented gap in VERIFICATION).
- **i18n**: `USE_I18N` on; no translations exist. Add Hindi message catalogs later.

## 4. Frontend

- Finish the design-pass stages from `docs` (Tailwind 4 `@theme`, hero, shell,
  dashboard). The brief is in the chat history; its full copy was never added to
  the repo - add it as `docs/DESIGN_PROMPT.md`.
- **Error boundaries**: add `app/error.tsx` and `app/not-found.tsx`.
- **Data layer**: `useApi` keeps previous data while reloading - good; add SWR-style
  dedupe/retry later, or adopt TanStack Query if the app grows.
- **Accessibility**: axe is not wired. Add `@axe-core/playwright` to e2e, focus
  traps in the Radix dialogs (Radix provides them - verify), `aria-live` for
  freshness changes, and skip-link coverage.
- **Forms**: server field errors are shown as a single banner; map DRF field
  errors into RHF via `setError`.
- **Performance**: the map is dynamically imported - keep it; check bundle size
  budget in CI (`next build` output).
- **Theme**: the light theme is the default in the store but the design brief is
  dark-first - flip the default to `system`.

## 5. Data and providers

- Add adapters for verified Delhi datasets (transport GTFS, emergency directory)
  and scheduled syncs with backoff and per-provider rate limits.
- Record provider licences/attribution on every payload (already in models) and
  render them where data is shown.
- Add a provider health dashboard (last success, last error, latency) - endpoints
  exist; the admin UI should surface them.
- OpenAQ: latest-reading measured_at is often hours old; show age prominently
  (freshness already does). Consider station-level filtering by distance.
- Events importer: add an SSRF allowlist and content-size caps before exposing it
  to admins.

## 6. Testing / QA

- Measure coverage (`pytest --cov`, `vitest --coverage`) and set a floor (60% now,
  raise over time).
- Add API permission-matrix tests per app (anonymous/citizen/staff/admin).
- Run Playwright e2e in CI against the docker-compose stack; expand the smoke spec
  into 5 flows (browse, login, report, AI unavailable, admin denied).
- Add a load test (k6 or locust) for public read endpoints.
- Add frontend tests for forms, the API client (CSRF retry) and the events page.

## 7. CI/CD

Already green: backend (MySQL+Redis), native, frontend, security, docker.
Add: coverage gate, e2e job, Trivy scan, SBOM upload, a release workflow
(tag + changelog), and a deploy workflow (staging first). Group Dependabot
updates by ecosystem to stop the PR flood.

## 8. Infrastructure / operations

- docker-compose: add backend/web healthchecks and `depends_on: condition:
  service_healthy`; pin image digests.
- Backups: schedule `mysqldump` + media archive, store off-host, and rehearse a
  restore (currently planned, not done).
- Observability: Django exposes Prometheus metrics; add alert rules (5xx rate,
  p95 latency, sync job failures) and Grafana dashboards checked into the repo.
- Logging: JSON logs with request ids (middleware already generates them).
- Deployment: document a real environment (staging + production), zero-downtime
  migrations, and rollback.

## 9. Native code

- CI compiles and tests both libraries. Add a benchmark harness before making any
  performance claim, and property-based tests for the parser (random truncation).

## 10. AI

- Now grounded in stored city data with source/freshness. Next: streaming
  responses, per-user quotas, history trimming (the full conversation is sent on
  every request), model fallback chains, and a guard so imported event text in
  the context cannot act as instructions (prompt injection).
- Fix the Google provider model id and verify it with a real key (*verify*:
  current Gemini Flash model name).

## 11. Documentation and community

- Update ARCHITECTURE.md with the `ai` app and the events importer.
- Add CONTRIBUTING.md, CODE_OF_CONDUCT.md, issue/PR templates, CHANGELOG.md and
  release tags.
- Add `docs/DESIGN_PROMPT.md` so the design brief lives with the code.

## 12. Prioritized plan

| Priority | Item | Effort |
|---|---|---|
| P0 | Rotate keys; secret scanning; LICENSE; fix media serving; build-arg API URL | hours |
| P0 | TLS + CSP; fail-fast SECRET_KEY | hours-days |
| P1 | Coverage + e2e in CI; branch protection; Dependabot grouping | days |
| P1 | Password reset, email verification, MFA | days |
| P1 | Backups + restore rehearsal; alert rules | days |
| P2 | AI quotas, streaming, history trimming | days |
| P2 | Design-pass stages 2-5; axe accessibility pass | weeks |
| P2 | Provider health UI; GTFS import; emergency dataset curation | weeks |
| P3 | i18n (Hindi), PWA, load testing, benchmarks | later |

Nothing in this document was verified on real devices, screen readers, slow
networks or a production MySQL with load - see `docs/VERIFICATION.md` for the
honest limits.
