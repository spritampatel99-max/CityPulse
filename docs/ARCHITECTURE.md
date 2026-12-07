# Architecture

## Shape

CityPulse is a **modular monolith**: one Django deployment with domain apps, plus a separate Next.js frontend, MySQL, Redis, Celery workers and optional native libraries. Microservices and Kubernetes are intentionally absent until a demonstrated need exists.

```
Browser ── Next.js (web) ── HTTP ── Nginx ── Django REST API ── MySQL (primary)
                                                  │  └── Redis (cache, throttling, Celery broker)
                                                  ├── Celery worker + beat ── provider adapters
                                                  └── native bridges: CFFI (C) / pybind11 (C++)
```

## Backend apps

| App | Responsibility |
|---|---|
| `accounts` | Custom user, profile, registration, session login/logout, admin user roles |
| `cities` | City, zone, location, department, public facility, city overview |
| `environment` | Weather observations/forecasts, air-quality stations/observations, sync tasks |
| `transport` | GTFS entities, transport alerts, traffic observations |
| `complaints` | Categories, complaints, status history, comments, assignments, attachments |
| `events` | City events and announcements |
| `notifications` | In-app notifications and read state |
| `emergency` | Verified emergency-service directory |
| `providers` | Provider registry, sync jobs, redacted request logs, adapter layer |
| `audit` | Append-only audit log and request-context middleware |
| `analytics` | City summaries, admin analytics, CSV export, native analytics bridge |
| `core` | Shared models (system settings), pagination, error envelope, permissions, freshness |

## Request flow

1. Nginx forwards `/api/` to Django and `/` to Next.js.
2. Session authentication (HttpOnly cookie) + CSRF for mutations.
3. DRF serializer validation → view/viewset → service logic → Django ORM in a transaction where needed.
4. Object-level permissions protect complaints (owner or staff).
5. Mutations by authenticated users are recorded in `audit_logs` with a request id, never with secrets or request bodies.
6. Responses use a consistent error envelope and paginated lists.

## Provider adapter flow

`ApiProvider` (metadata + `secret_ref`) → adapter (`http_get_json` with timeout, retries/backoff, redacted URL logging) → normalized result with `retrieved_at` → Celery sync task → domain observation rows (`data_source`, `measured_at`, `retrieved_at`) → API payload with `freshness`.

- Credentials are read server-side from the environment (for example `OPENAQ_API_KEY`); the frontend never receives them.
- A provider failure never crashes the application: it is logged and the API reports `unavailable`.
- No adapter substitutes fabricated data on failure.

## Freshness taxonomy

| State | Meaning |
|---|---|
| `live` | Reserved for verified real-time feeds (e.g. GTFS-Realtime when configured) |
| `recent` | Real stored data within its per-domain TTL |
| `historical` | Real data older than the TTL (flagged `stale`) or explicitly historical series |
| `simulated` | Demo content, always labelled |
| `unavailable` | Missing, not configured, or provider failed. Never zero |

Thresholds live in `apps/core/freshness.py` and are deliberately conservative.

## Multi-city model

`cities.City` is a first-class row. Every domain record references a city directly or through a station/location. APIs accept `?city=<slug|id>`. Adding a city is data + provider configuration, not a schema redesign. Roles can be scoped to a city and department.

## Native engines

- **C** (`backend/native/c_sensor_parser`): bounds-checked binary/CSV sensor parsing into caller-owned buffers; exposed via CFFI with an equivalent Python fallback.
- **C++** (`backend/native/cpp_analytics`): batch summaries, rolling mean, trend and anomaly detection; exposed via pybind11 with a Python fallback.
- Python and Django remain the main backend. No performance claim is made without benchmarks.

## Frontend

Next.js App Router with a shared `AppShell` (sidebar, navbar, notifications, profile), reusable components (required set under `web/components/app`), Zustand for UI state, React Hook Form + Zod for forms, Recharts for charts and Leaflet for maps. Pages are API-driven; failures render `ErrorState`/`unavailable` rather than fake data.
