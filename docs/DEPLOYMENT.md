# Deployment

## Environments

| Environment | Purpose | Configuration |
|---|---|---|
| Development | Local work | `.env`/shell variables, debug allowed |
| Staging | Smoke tests before release | Separate secrets and database |
| Production | Live service | HTTPS, debug off, backups, monitoring |

No production secret belongs in the repository or a CI workflow file.

## Configuration

Copy `.env.example` to `.env` and fill values. Docker Compose reads `.env`; for local development export the same variables in your shell.

Required for production:
- `DJANGO_SECRET_KEY` (long random value)
- `DJANGO_DEBUG=false`
- `DJANGO_ALLOWED_HOSTS`, `DJANGO_CORS_ALLOWED_ORIGINS`, `DJANGO_CSRF_TRUSTED_ORIGINS`
- `DB_ENGINE=mysql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`
- Provider credentials only when used (e.g. `OPENAQ_API_KEY`), via a secret manager

## Docker Compose

```bash
cp .env.example .env
# edit .env: DB_PASSWORD, DB_ROOT_PASSWORD, DJANGO_SECRET_KEY, hosts
docker compose up --build -d
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_demo
docker compose exec backend python manage.py createsuperuser
```

Services: MySQL, Redis, Django (Gunicorn), Celery worker, Celery beat, Next.js, Nginx on port 80. A monitoring profile adds Prometheus/Grafana (see `docs/OPERATIONS.md`).

## Nginx and TLS

`nginx/nginx.conf` proxies `/api/` and `/media/` to Django and `/` to Next.js, with security headers and a 6 MB upload limit. Terminate TLS at Nginx (certbot or your load balancer) and redirect HTTP to HTTPS in production. Keep the API and frontend on the same site so session cookies work.

## Database migrations

```bash
docker compose exec backend python manage.py migrate --plan   # review
docker compose exec backend python manage.py migrate
```

- Back up before every production migration.
- Use expand/contract for zero-downtime changes.
- Migrations are generated in development and committed; CI verifies none are missing.

## Backups and recovery

- Nightly `mysqldump --single-transaction` plus volume snapshots; encrypt and store off-site.
- Keep media (complaint attachments) backed up separately.
- **Rehearse restore**: restore into a staging database, run migrations, and smoke-test the API. A backup that has never been restored is not a verified backup.

## Rollback

1. Re-deploy the previous image tags.
2. If a migration must be reverted, restore the pre-migration backup (preferred) or run the reverse migration when it is safe.
3. Verify `/api/v1/ready/` and smoke tests.

## Scaling path

Start with the modular monolith. When needed: add Gunicorn workers/instances behind the proxy, MySQL read replicas for analytics, Redis caching, more Celery workers, then split services only on demonstrated need. Kubernetes is intentionally not used.

## Health and smoke checks

```bash
curl http://localhost/api/v1/health/
curl http://localhost/api/v1/ready/
```
