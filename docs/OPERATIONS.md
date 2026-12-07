# Operations

## Logging

- Django/application logs to stdout (container logs); JSON formatting can be enabled with a logging configuration for production.
- `api_request_logs` records provider calls with **redacted** URLs, status, latency and error codes.
- `audit_logs` records authenticated mutations with actor, action, resource, IP, user agent and request id.
- Never log passwords, tokens, provider keys, request bodies or sensitive personal data.
- Rotate and retain logs according to policy; keep audit logs longer than application logs.

## Health endpoints

| Endpoint | Purpose |
|---|---|
| `/api/v1/live/` | process alive |
| `/api/v1/health/` | basic service health |
| `/api/v1/ready/` | database connectivity (503 if unavailable) |

## Metrics and dashboards

`django-prometheus` exposes Prometheus metrics at `/api/v1/metrics` (HTTP counts/latencies, Python/process metrics).

The monitoring profile in `docker-compose.yml` runs Prometheus and Grafana:

```bash
docker compose --profile monitoring up -d prometheus grafana
```

- Prometheus scrapes `backend:8000/api/v1/metrics` (see `infrastructure/prometheus/prometheus.yml`).
- Grafana is auto-provisioned with a Prometheus data source (see `infrastructure/grafana/`).
- Build dashboards for API latency, error rate, request volume, provider sync failures and Celery queue depth. Dashboard JSON is intentionally not shipped; provision a data source and create the panels you need.

## Alerting (recommended)

Alert on: API 5xx rate, latency p95, `/ready/` failing, provider sync failures, stale data beyond its freshness TTL, Celery queue backlog, disk/database capacity, backup failure. Route to on-call with runbooks.

## Schedules

Celery beat runs configured provider syncs. Use the `/admin/sync-jobs/` API to inspect last status/error. A failed sync is reported honestly; it never falls back to fabricated data.

## Backup and retention

See `docs/DEPLOYMENT.md`. Rehearse restore, keep audit logs per policy, and purge stale sessions/logs.

## Incident response

1. Check `/ready/`, container health and provider logs.
2. If a provider is down, confirm the API reports `unavailable` (it must not show stale data as live).
3. Roll back the last deployment if the fault is application-side.
4. Restore from backup if data is corrupted, then verify migrations.
5. Record the incident and follow-up actions in the issue log.
