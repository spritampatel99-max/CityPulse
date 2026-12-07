# Database

Primary database: **MySQL 8** (InnoDB, `utf8mb4`). Django migrations are the schema source of truth. SQLite is supported only for throwaway local checks.

## Conventions

- Surrogate primary keys (`BigAutoField`); public objects add a UUID field.
- Foreign keys with explicit `on_delete`; indexes on hot filters; unique constraints for imported observations.
- All timestamps stored in UTC (`USE_TZ=True`), displayed per city timezone by the client.
- Latitude/longitude use decimal degrees with serializer range validation (-90..90 / -180..180).
- Measurements are **nullable**: `NULL` means missing, never zero.
- Historical observations are kept; imports use unique constraints (`station, parameter, measured_at`) so duplicates are not inserted.

## Entity groups

### Identity
- `accounts_user` – custom user (role, city/department scope, email verified, last login)
- `accounts_userprofile` – display name, phone, language, timezone, notification preferences

Roles are an enum on the user (`citizen`, `moderator`, `department_staff`, `department_lead`, `city_admin`, `super_admin`) plus Django staff/superuser flags. This keeps the permission model auditable and small; scoping is via `city` and `department` fields.

### City information
- `cities_city` – name, slug, country, timezone, coordinates
- `cities_cityzone`, `cities_location`, `cities_department`, `cities_publicfacility`

### Environment
- `environment_weatherobservation` – provider, measured/retrieved timestamps, nullable metrics, `data_source`, raw payload
- `environment_weatherforecast` – issued time, JSON payload
- `environment_airqualitystation` – provider + external id (unique), location, source, verification
- `environment_airqualityobservation` – station, parameter, nullable value, unit, measured time; unique per station/parameter/time

### Transport
- `transport_transportagency`, `transport_transportroute`, `transport_transportstop`
- `transport_transporttrip`, `transport_transportstoptime`, `transport_transportcalendar`
- `transport_transportalerts`
- `transport_trafficobservation` – provider, observed/retrieved timestamps, nullable speed, `data_source`

### Complaints
- `complaints_complaintcategory`
- `complaints_complaint` – tracking number (unique), city, citizen, category, status, department, assigned staff, duplicate link, resolved/closed timestamps
- `complaints_complaintattachment` – private storage key, randomized stored name, MIME, size, checksum, scan status
- `complaints_complaintassignment`, `complaints_complaintstatushistory`, `complaints_complaintcomment` (internal flag)

Status values: `submitted`, `under_review`, `assigned`, `in_progress`, `resolved`, `rejected`, `closed`. Transitions are validated server-side.

### Public information
- `events_cityevent`, `events_announcement`
- `notifications_notification`
- `emergency_emergencyservice` – verified contacts only, source + verification date

### Platform
- `providers_apiprovider` – metadata + `secret_ref` (never the secret)
- `providers_apisyncjob` – last run/status/error/records
- `providers_apirequestlog` – redacted URL, status, latency, error
- `audit_auditlog` – actor, action, resource, request id, IP, no bodies/secrets
- `core_systemsetting` – key/value; secret settings store references only

## Relationships (simplified)

```
City 1─* Location, Department, Complaint, Event, Announcement, EmergencyService, TransportAgency
Provider 1─* WeatherObservation, AirQualityStation, TrafficObservation, SyncJob, RequestLog
AirQualityStation 1─* AirQualityObservation
Complaint 1─* Attachment, Assignment, StatusHistory, Comment
User 1─* Complaint (citizen), Notification, AuditLog
Department 1─* Complaint
```

## Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

- Migrations are committed (`makemigrations --check` runs in CI).
- Back up before migrating in production; use expand/contract for zero-downtime changes.
- Data migrations are separate from schema migrations.
- Restore is rehearsed, not assumed (see `docs/DEPLOYMENT.md`).
