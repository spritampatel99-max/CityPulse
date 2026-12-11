# CityPulse - 100+ improvement/modification backlog

Generated as a concrete backlog for this repo. "done" = implemented in this update; "planned" = next candidates.

Total items: **118** (done: 16, planned: 102).

## Config

- [x] Add a single default API/key holder file (`config/api-keys.env`) for all required keys
- [x] Add gitignored local secrets override (`config/api-keys.local.env`)
- [x] Load config files automatically from backend settings (no manual export needed)
- [x] Support `CITYPULSE_KEYS_FILE` / `CITYPULSE_CONFIG_DIR` env overrides for custom key file location
- [x] Never override real exported env vars with placeholder file values
- [x] Add safe `/api/v1/config/status/` endpoint (reports configured/missing, never returns secrets)
- [x] Add `web/.env.example` aligned with the central config
- [x] Add `config/README.md` explaining where to paste keys
- [x] Update root README with one-file key setup steps
- [x] Ignore local key files in `.gitignore` (`config/*.local.env`, etc.)
- [ ] Validate required keys on startup and log a clear warning table (no secret values)
- [ ] Add `python manage.py check_config` management command
- [ ] Add `.env` -> `config/api-keys.env` migration note in docs
- [ ] Add sample docker-compose override that mounts `config/api-keys.local.env`
- [ ] Support per-environment key files (`api-keys.staging.env`) selected by `APP_ENV`
- [ ] Add typed settings validation for all env vars
- [ ] Document every key with owner, scope, rotation guidance in config file
- [ ] Add secret rotation checklist to SECURITY.md

## AI

- [x] Make Google model configurable via `GOOGLE_AI_MODEL`
- [x] Make Groq model configurable via `GROQ_MODEL` and default to a current model
- [x] Make OpenRouter model configurable via `OPENROUTER_MODEL`
- [x] Clearer provider errors that point to `config/api-keys.env`
- [x] Ollama connection error explains how to start/pull model
- [x] AI page shows config-status link and points to central key file

## DX

- [ ] Add `make setup`/PowerShell script to copy example configs and run migrations
- [ ] Add one-command dev launcher (backend+web) script
- [ ] Add pre-commit hooks (ruff/black/eslint/typecheck)
- [ ] Add devcontainer / Codespaces config
- [ ] Add Makefile/taskfile for common commands

## Security

- [ ] Enforce DJANGO_SECRET_KEY strength check in production
- [ ] Add rate-limit to /api/v1/config/status/
- [ ] Add CSP nonce-based policy for frontend
- [ ] Add security headers audit (Permissions-Policy, COOP/COEP where safe)
- [ ] Encrypt API provider secrets at rest when stored in DB
- [ ] Add login attempt lockout/backoff
- [ ] Add MFA/TOTP option for admin users
- [ ] Add API key scope/expiry model for provider credentials
- [ ] Add dependency vulnerability scanning in CI (pip-audit/npm audit)
- [ ] Add SAST (bandit/semgrep) CI job
- [ ] Redact secrets from logs with a logging filter
- [ ] Add audit log entry when config status is viewed in admin context
- [ ] Validate NEXT_PUBLIC_API_BASE_URL format at startup
- [ ] Add CSRF failure monitoring/metrics

## Backend

- [ ] Add DB connectivity retry with backoff on startup
- [ ] Make Redis optional with graceful fallback when unavailable
- [ ] Add health check that reports DB/Redis/provider readiness separately
- [ ] Return structured error codes for all API errors
- [ ] Add pagination defaults/limits consistently across endpoints
- [ ] Add request ID to all responses and logs
- [ ] Add idempotency keys for complaint creation
- [ ] Normalize timezone handling for all timestamps (store UTC, display city TZ)
- [ ] Add soft-delete/archival for complaints and events
- [ ] Add DB indexes for common query patterns (city+created_at, status)
- [ ] Add constraint: one current weather observation per city/provider window
- [ ] Add caching layer for read-heavy endpoints (weather/AQI summary)
- [ ] Add ETag/Last-Modified caching for public GET endpoints
- [ ] Add provider sync status endpoint per city
- [ ] Add management command to test each configured provider
- [ ] Add background job to refresh weather/AQI on schedule with backoff
- [ ] Handle OpenAQ 429/rate-limit with retry-after
- [ ] Add city geocoding bootstrap command (Nominatim)
- [ ] Add data freshness evaluator service with explicit thresholds per source
- [ ] Add unit tests for config loader precedence/placeholder behavior
- [ ] Add tests for /api/v1/config/status/ (no secrets leak)
- [ ] Add tests for AI provider model env overrides

## API

- [ ] Document config status endpoint in OpenAPI schema with examples
- [ ] Version the config status response
- [ ] Add `/api/v1/config/providers/` admin-only detailed provider health (masked)
- [ ] Add OpenAPI examples for error responses
- [ ] Add consistent `data_source`/`freshness` fields to all reading endpoints

## Frontend

- [ ] Add a Settings/Status page showing configured providers (calls /config/status/)
- [ ] Show "data unavailable" empty states with source/freshness reason on all cards
- [ ] Add global API error boundary/toast with retry
- [ ] Add loading skeletons for dashboard cards
- [ ] Add offline/network-error banner
- [ ] Add map fallback when tiles fail to load
- [ ] Make city selector persistent and URL-synced
- [ ] Add accessible form error summaries
- [ ] Add dark/light theme toggle persistence tests
- [ ] Add i18n scaffolding for multi-city/language support
- [ ] Add "last updated" timestamp on every data card
- [ ] Add manual refresh button per data panel
- [ ] Add provider/freshness badge component reused across pages
- [ ] Add admin config page (reads /config/status/, no secrets)
- [ ] Fix/confirm tsconfig build info not causing noisy diffs

## Data

- [ ] Add provider adapter for India data.gov.in datasets
- [ ] Add GTFS schedule importer with validation report
- [ ] Add AQI display only when provider supplies AQI (guard in serializer/UI)
- [ ] Add weather forecast confidence/source metadata display
- [ ] Add traffic "unavailable" state unless verified feed configured
- [ ] Add Nominatim geocode proxy with caching/rate-limit
- [ ] Add Overpass query builder with bounding-box limits

## Reliability

- [ ] Add Celery task timeouts/retries for provider syncs
- [ ] Add circuit breaker for external provider calls
- [ ] Add request timeout constants per provider
- [ ] Add connection pooling/reuse for provider HTTP clients
- [ ] Add gzip/brotli compression via Nginx for static/api responses

## Performance

- [ ] Add select_related/prefetch_related audit for list endpoints
- [ ] Add DB query count tests for dashboard endpoints

## Observability

- [ ] Add structured JSON logging option
- [ ] Expose Prometheus metrics for provider success/failure/latency
- [ ] Add Sentry integration guarded by env key
- [ ] Add health dashboard in Grafana for provider freshness

## Testing

- [ ] Add Playwright e2e for login+dashboard with seeded data
- [ ] Add backend tests for env loader precedence
- [ ] Add contract tests for provider adapters (mocked HTTP)
- [ ] Add migration/seed smoke test in CI
- [ ] Add frontend unit tests for config status rendering
- [ ] Run mypy/ruff in CI for backend

## CI

- [ ] Pin and auto-update GitHub Actions with dependabot
- [ ] Add build cache for pip/npm in CI
- [ ] Add Docker image build + smoke test job

## Docs

- [ ] Add TROUBLESHOOTING.md for common setup/key issues
- [ ] Add ARCHITECTURE diagram for config loading and providers
- [ ] Add API key matrix table (which feature needs which key)
- [ ] Add production secret-manager deployment examples

## Product

- [ ] Add "demo mode" banner when running on simulated data
- [ ] Add per-city feature flags (weather/air/transport enabled)

## Notes
- Never commit real secrets. Use `config/api-keys.local.env` (gitignored) or a secret manager.
- The app must remain honest: missing/stale/simulated data is labeled, never shown as live.
