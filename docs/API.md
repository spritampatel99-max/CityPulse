# API

Base path: `/api/v1`. Interactive OpenAPI documentation is served at `/api/v1/docs/`; the schema is at `/api/v1/schema/` (also exported as a CI artifact).

## Conventions

- JSON; UTC ISO-8601 timestamps; snake_case fields.
- **Authentication:** Django session cookie (`HttpOnly`, `SameSite=Lax`, `Secure` outside debug). Mutations require the CSRF token (`X-CSRFToken`); `GET /api/v1/auth/csrf/` sets it.
- **Authorization:** role-based plus object-level for complaints.
- **Pagination:** DRF page-number pagination (`count`, `next`, `previous`, `results`); `?page=`, `?page_size=` (max 100).
- **Filtering/search/ordering:** query parameters per viewset (for example `?status=assigned&search=pothole&sort=-created_at`).
- **Errors:** `{"error": {"code", "message", "details", "request_id"}}`.
- **Throttling:** anonymous 120/min, users 300/min, login/registration 10/min.
- **Rate-limited provider data** is cached and never fetched directly by the browser.

## Endpoints

### Identity
| Method | Path | Notes |
|---|---|---|
| POST | `/auth/register/` | username, email, password, optional display_name |
| POST | `/auth/login/` | session login |
| POST | `/auth/logout/` | invalidate session |
| GET | `/auth/csrf/` | sets CSRF cookie |
| GET/PATCH | `/users/me/` | profile read/update |

### City
| GET | `/cities/` | `?slug=`, `?is_active=` |
| GET | `/cities/{id}/overview/` | aggregated cards with freshness |
| CRUD | `/cities/`, `/departments/`, `/facilities/` | writes require administrator |
| GET | `/locations/` | `?city=&location_type=&min_lat=&max_lat=&min_lon=&max_lon=` |

### Environment
| GET | `/weather/current/` | `?city=<slug|id>` |
| GET | `/weather/forecast/` | |
| GET | `/weather/history/` | `?start=&end=` |
| GET | `/air-quality/current/` | only available pollutants |
| GET | `/air-quality/stations/` | |
| GET | `/air-quality/history/` | `?station=&parameter=&start=&end=` |

Weather/air-quality payloads include `freshness`, `provider`, `measured_at`, `retrieved_at`, `attribution`; missing data returns `data: null` with `freshness: "unavailable"` and a reason.

### Transport and traffic
| GET | `/transport/routes/` | `?search=` |
| GET | `/transport/stops/` | |
| GET | `/transport/alerts/` | |
| GET | `/transport/schedule/` | `?stop_id=&route_id=` (GTFS schedule, not live) |
| GET | `/transport/vehicle-positions/` | `unavailable` unless a verified realtime feed exists |
| GET | `/traffic/current/` | honest `unavailable` without a verified source |
| GET | `/traffic/history/` | paginated observations |

### Complaints
| POST | `/complaints/` | citizen; returns tracking number |
| GET | `/complaints/` | `?status=&category=&mine=true&search=` |
| GET/PATCH | `/complaints/{id}/` | reporter (limited) or staff (workflow) |
| GET/POST | `/complaints/{id}/comments/` | internal comments staff-only |
| GET | `/complaints/{id}/history/` | reporter/staff |
| GET/POST | `/complaints/{id}/attachments/` | reporter/staff; JPEG/PNG/WebP ≤5 MB |
| GET | `/complaints/{id}/attachments/{aid}/download/` | reporter/staff |
| GET | `/complaint-categories/` | active categories |

Valid transitions: `submitted → under_review|rejected|closed`; `under_review → assigned|rejected|closed`; `assigned → in_progress|rejected|closed`; `in_progress → resolved|rejected|closed`; `resolved|rejected → closed`.

### Public information
| GET | `/events/`, `/events/{id}/` | administrators create/update |
| GET | `/announcements/` | |
| GET | `/emergency-services/` | verified records only; `?service_type=&search=` |
| GET | `/notifications/` | authenticated; `?read=false` |
| PATCH | `/notifications/{id}/read/` | |
| PATCH | `/notifications/read_all/` | |

### Analytics and administration
| GET | `/analytics/summary/` | public city summary with coverage notes |
| GET | `/admin/dashboard/` | staff |
| GET | `/admin/analytics/` | staff |
| GET | `/admin/analytics/export/` | CSV |
| CRUD | `/admin/users/`, `/admin/providers/`, `/admin/sync-jobs/`, `/admin/request-logs/`, `/admin/audit-logs/`, `/admin/settings/`, `/admin/complaint-categories/` | administrator |

### Operations
| GET | `/health/`, `/live/`, `/ready/` | liveness/readiness |
| GET | `/metrics` | Prometheus metrics (mounted under `/api/v1/metrics`) |
