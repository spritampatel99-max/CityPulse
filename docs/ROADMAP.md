# Roadmap and status

Legend: **Done** in this build · **Partial** · **Planned**

## Delivered in this build

- Django/DRF backend with 11 domain apps, custom session auth, RBAC and object-level complaint permissions (Done)
- MySQL schema via migrations; SQLite only for local checks (Done)
- Provider adapter layer with retries, timeouts, redacted request logs and secret references (Done)
- Weather + air-quality sync tasks and honest `unavailable` responses (Done)
- Complaint workflow with tracking numbers, validated transitions, history, comments, attachments, duplicate hint and notifications (Done)
- City overview, transport/traffic endpoints, emergency directory, events/announcements, analytics + CSV export, admin endpoints (Done)
- Next.js frontend: 20+ pages with the required reusable components, dark/light mode, responsive sidebar, Leaflet map, Recharts charts, RHF+Zod forms (Done)
- C sensor parser (CFFI bridge + Python fallback) and C++ analytics (pybind11 bridge + Python fallback) with CMake and tests (Done as source; **not compiled here**)
- Docker, Compose, Nginx, GitHub Actions CI, Dependabot, Prometheus/Grafana configuration (Done as configuration)
- Docs: architecture, database, API, providers, security, deployment, testing, operations, verification (Done)

## Planned next

1. Re-verify provider docs/terms; obtain keys; run real syncs in staging.
2. Import verified GTFS schedule data (importer command) and evaluate any verified realtime feed.
3. Curate a verified Delhi emergency-services dataset with sources and dates.
4. Email notifications, then WebSocket notifications (Django Channels) once stable.
5. Native code: compile and run tests in CI; benchmark against Python before any performance claim.
6. Coverage tooling, more integration tests, Playwright E2E in CI, load tests.
7. Administrator MFA, PDF export, advanced duplicate detection, customizable dashboard.
8. Penetration test, privacy/legal review, restore rehearsal, then production launch.

## Risk register (summary)

| Risk | Mitigation |
|---|---|
| Provider outage or rate limit | Adapters, cache, `unavailable` state, request logs |
| No verified live traffic/transit feed | Show `unavailable`/historical; never fake live data |
| Missing AQI from source | Never compute or invent AQI |
| Unverified emergency contacts | Import only verified records with source/date |
| Native code not compiled here | CI native job; fallbacks keep the app working |
| Secrets leaked | Secret refs, env-only credentials, redaction |
| Scope creep | Phased roadmap, documented gaps |
