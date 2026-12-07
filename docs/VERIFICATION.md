# Verification report

This file records exactly what was checked while building this project and what was not. Do not treat unverified items as done.

## Environment of this build

| Tool | Availability |
|---|---|
| Node.js / npm | Available |
| Python 3.12 / pip | Available |
| C/C++ compiler (gcc, g++, clang, cl) | **Not available** |
| CMake | **Not available** |
| MySQL server | **Not available locally** |
| Redis server | **Not available locally** |

## Verified (commands actually run)

### Backend
- `python manage.py check` → **no issues**.
- `python manage.py makemigrations` → migrations generated and committed.
- `python manage.py migrate` on a throwaway SQLite database → applied.
- `python -m pytest` → **12 passed** (health, metrics, registration/login/me/logout, bad password, complaint workflow with notification, invalid transition, other citizen forbidden, invalid coordinates, attachment validation, weather unavailable ≠ zero, freshness taxonomy, air-quality sync without a key).

The backend test run used **SQLite** as a local stand-in. MySQL is the supported primary database but was not available on this machine, so MySQL-specific behaviour (spatial columns, strict SQL mode, collation) was **not executed here**; CI runs the suite against MySQL 8.

### Frontend
- `npm run typecheck` (`tsc --noEmit`) → passed.
- `npm test` (Vitest + React Testing Library) → **3 passed** (freshness labels, unavailable state, status badge).
- `npm run build` (Next.js production build) → **compiled successfully**, 21 routes generated.
- `npm install` → installed; Next.js was upgraded from 14.2.5 to the patched 14.2.35 after npm reported a security advisory.

### Audit fixes made during review
- Router basename collision for the admin complaint-category endpoint.
- Unbalanced parenthesis in `apps/transport/api.py`.
- Anonymous `?mine=true` complaint listing could raise an error → now returns an empty set.
- Complaint update now validates latitude/longitude ranges.
- Status-history note is captured from the request.
- `SECURE_SSL_REDIRECT` is configurable via `DJANGO_SECURE_SSL_REDIRECT`.
- Vitest `@` alias failed on Windows paths → fixed with `fileURLToPath`.
- Frontend `ErrorState` accepts React nodes; removed unsafe casts.
- Next.js patched to a non-vulnerable version.

## Not verified here (be honest about these)

- **C and C++ code was not compiled or executed** (no compiler/CMake on this machine). The sources, CMake projects and unit tests are provided; CI has a native job. Compilation must be confirmed before claiming them working.
- **MySQL-specific schema behaviour** was not executed locally (no MySQL server).
- **Redis/Celery** were not running; task code was tested only for the "no API key → unavailable" path.
- **Playwright E2E tests were not run** (no running stack during the build).
- **Docker images were not built** (no Docker in this environment).
- **GitHub Actions workflow was not executed** (it runs when pushed to GitHub).
- **Real provider calls** (Open-Meteo/OpenAQ) were not made against live services in the build; adapters are implemented from documented API shapes and must be re-verified with current docs and credentials.
- **Emergency directory and transport data are empty by default.** No verified dataset was fabricated; administrators import verified records.
- Provider rate limits and licences are a research summary and must be re-checked.
- Test coverage percentages are not measured (coverage tooling not configured yet).

## Known gaps for production

- Email notifications and WebSocket realtime are not implemented (in-app notifications are).
- MFA for administrators, PDF export (CSV is implemented), duplicate-detection tuning and GTFS importer command are future work.
- A production penetration test and legal/privacy review are required.
