# CityPulse

Smart City Information & Management Platform. A multi-city Django REST backend with a Next.js dashboard: weather, air quality, maps, transport, traffic, citizen complaints, emergency directory, events, notifications, analytics and administration.

**Demo city:** Delhi, India. Additional cities are configuration data, not a redesign.

## Data honesty policy (core rule)

Every reading carries its provider, timestamps, units and a freshness state: `live`, `recent`, `historical`, `simulated` or `unavailable`.

- Simulated or stale data is **never** displayed as live.
- Missing measurements are **not** zero.
- AQI is only shown when the source supplies it. CityPulse never calculates or invents an AQI.
- No verified live traffic or transit source means `unavailable`, not fabricated congestion or vehicle positions.
- Emergency contacts are shown only from verified records; CityPulse never fabricates addresses or phone numbers.
- Emergency directory is **not** a dispatch service.

## Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js 14 (App Router), React, TypeScript, Tailwind CSS, shadcn-style UI, Zustand, React Hook Form, Zod, Recharts, Leaflet, Framer Motion |
| Backend | Python, Django 4.2, Django REST Framework, Django ORM, Celery, Redis |
| Database | MySQL 8 (primary), Redis (cache/tasks) |
| Native | C sensor parser via CFFI; C++ analytics via pybind11 |
| Delivery | Docker, Docker Compose, Nginx, GitHub Actions |

## Repository layout

```
CityPulse/
├── backend/        Django API, provider adapters, tests, native C/C++ sources
├── web/            Next.js application, components, tests, e2e
├── nginx/          Reverse proxy configuration
├── docs/           Architecture, API, database, security, deployment, testing, providers, verification
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## Quick start (development)

### 1) Configure API keys (one file)

All keys/secrets live in one place: **config/api-keys.env** (a committed template with every key).

1. Open config/api-keys.env and paste your keys (AI providers, OpenAQ, DB password, etc.).
2. For real secrets, copy it to config/api-keys.local.env (gitignored) and put real values there:
   - cp config/api-keys.env config/api-keys.local.env  (or copy in Explorer)
3. Restart the backend. Check what is configured (no secrets revealed): GET /api/v1/config/status/.

> The app runs without most keys. Missing data shows as **unavailable** (never faked). AI chat works locally with **Ollama** (no key) if you run ollama pull llama3.2.

### 2) Backend (MySQL + Redis expected)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Export configuration (never commit real secrets)
$env:DJANGO_SECRET_KEY="dev-only-change-me"
$env:DJANGO_DEBUG="true"
$env:DB_ENGINE="mysql"
$env:DB_NAME="citypulse"
$env:DB_USER="citypulse"
$env:DB_PASSWORD="<your password>"
$env:DB_HOST="127.0.0.1"
$env:REDIS_URL="redis://127.0.0.1:6379/0"

python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

For a throwaway local check you may use SQLite (`DB_ENGINE=sqlite`, `DB_NAME=check.sqlite3`). MySQL is the supported primary database.

### Frontend

```powershell
cd web
npm install
$env:NEXT_PUBLIC_API_BASE_URL="http://localhost:8000/api/v1"
npm run dev
```

Open http://localhost:3000. API docs: http://localhost:8000/api/v1/docs/. Config status (no secrets): http://localhost:8000/api/v1/config/status/.

### Docker Compose

```powershell
Copy-Item .env.example .env
# Set DB_PASSWORD and DB_ROOT_PASSWORD in .env (required)
docker compose up --build
```

## Seed data

`python manage.py seed_demo` creates Delhi, departments and complaint categories only. It does **not** invent environmental or emergency data.

- `--demo` adds clearly labelled **simulated** weather, air quality and traffic samples (`data_source=simulated`) plus sample event/announcement content.
- `--admin` creates an administrator **only** when `DEMO_ADMIN_PASSWORD` is set in the environment. No password is hardcoded.

## Data providers

Adapters live in `backend/apps/providers/adapters/`. Credentials are read server-side only and referenced by name (`secret_ref`), never stored in the database or frontend.

| Provider | Purpose | Credential |
|---|---|---|
| Open-Meteo | Weather forecast/history | None for non-commercial use (verify current terms) |
| OpenAQ | Air-quality station observations | `OPENAQ_API_KEY` |
| OpenStreetMap / Overpass / Nominatim | Map data, facilities, geocoding | None; respect usage policy and attribution |
| data.gov.in | Public datasets where appropriate | `DATA_GOV_IN_API_KEY` |
| GTFS Schedule/Realtime | Public transport where a verified feed exists | Feed-specific |

Provider terms, rate limits and Delhi availability must be re-verified before production use. See `docs/PROVIDERS.md`.

## Tests

```powershell
# Backend (SQLite check; CI uses MySQL)
cd backend
$env:DB_ENGINE="sqlite"; $env:DB_NAME="check.sqlite3"
python -m pytest

# Frontend
cd web
npm run typecheck
npm test
npm run build
```

Native components (requires CMake + a C/C++ toolchain):

```bash
cmake -S backend/native/c_sensor_parser -B build/c && cmake --build build/c && ctest --test-dir build/c --output-on-failure
cmake -S backend/native/cpp_analytics -B build/cpp && cmake --build build/cpp && ctest --test-dir build/cpp --output-on-failure
```

## Security

Session authentication with HttpOnly/Secure/SameSite cookies, CSRF protection, role-based permissions, object-level complaint access, rate limiting, upload validation (magic bytes, size, randomized names), audit logging, secret references, and no secrets in source. See `docs/SECURITY.md`.

## Documentation

- `docs/ARCHITECTURE.md` – system, modules, data flow
- `docs/API.md` – endpoint overview; generated OpenAPI at `/api/v1/schema/`
- `docs/DATABASE.md` – entities and relationships
- `docs/PROVIDERS.md` – provider research and limitations
- `docs/SECURITY.md` – controls and threat model
- `docs/DEPLOYMENT.md` – environments, Docker, migrations, backups
- `docs/TESTING.md` – test strategy and coverage
- `docs/OPERATIONS.md` – logging, monitoring, alerts
- `docs/VERIFICATION.md` – exactly what was verified in this build

---

## License

Released under the [MIT License](LICENSE).
