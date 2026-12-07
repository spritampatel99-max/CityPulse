# Testing

## Layers

| Layer | Tools | Location |
|---|---|---|
| Backend unit/integration | pytest, pytest-django, DRF APIClient | `backend/tests/` |
| Database | MySQL in CI (SQLite allowed for local checks) | CI service |
| Native C | CTest + assert-based tests | `backend/native/c_sensor_parser/tests` |
| Native C++ | CTest + assert-based tests | `backend/native/cpp_analytics/tests` |
| Frontend unit/component | Vitest + React Testing Library | `web/tests/` |
| End-to-end | Playwright | `web/e2e/` |
| API contract | OpenAPI schema generation (`drf-spectacular`) | CI artifact |
| Security/dependencies | pip-audit, npm audit, Dependabot | CI |

## Backend coverage (current tests)

- health endpoint
- registration, login, `/users/me/`, logout
- failed login
- complaint creation → status workflow → history → notification
- invalid status transition rejected
- another citizen cannot modify a complaint
- invalid coordinates rejected
- attachment MIME/magic-byte validation and successful PNG upload
- weather `unavailable` is not zero
- freshness taxonomy (simulated/recent/historical/unavailable)
- air-quality sync without an API key returns `unavailable`

## Commands

```powershell
# Backend
cd backend
$env:DB_ENGINE="sqlite"; $env:DB_NAME="check.sqlite3"
python -m pytest

# Frontend
cd web
npm run typecheck
npm test
npm run build
npm run test:e2e   # requires the app running at E2E_BASE_URL

# Native
cmake -S backend/native/c_sensor_parser -B build/c && cmake --build build/c && ctest --test-dir build/c
cmake -S backend/native/cpp_analytics -B build/cpp && cmake --build build/cpp && ctest --test-dir build/cpp
```

## Coverage policy

Test coverage measurement (`pytest-cov`, `vitest --coverage`) is **not configured** in this build. This is a known gap: do not claim a coverage percentage. Add coverage tooling before release and explain any uncovered critical path.

## Required scenarios before release

Successful/failed login; unauthorized and forbidden access; complaint creation and transition; upload rejection; missing external API; timeout; rate limit; missing environmental measurement; invalid map coordinates; database connection failure; failed background task; notification failure. The current suite covers several of these; the rest are release-gate work.
