# Security

## Authentication and sessions

- Django session authentication; cookies are `HttpOnly`, `SameSite=Lax`, and `Secure` outside debug.
- CSRF protection is enforced by Django for session-authenticated mutations; the SPA fetches `/api/v1/auth/csrf/` when needed.
- Argon2 (fallback PBKDF2) password hashing; Django password validators (minimum length 10).
- Login and registration are rate-limited (`10/min` scope) and return generic credential errors.
- Sessions rotate on login and are invalidated on logout.
- Administrator accounts are ordinary users flagged `is_staff`/`is_superuser` with an admin role; role changes are audited.

## Authorization

- Role-based checks: `IsAdminRole`, `IsStaffRole`, `IsOwnerOrStaff`.
- Object-level complaint access: reporters may edit only their own eligible complaints; staff may manage workflow fields; internal comments are staff-only; attachments are owner/staff-only.
- No client-side check is trusted; the frontend only hides controls.

## Input, output and uploads

- DRF serializers validate all input; coordinates are range checked; status transitions are allow-listed.
- ORM queries only (no string-concatenated SQL).
- React escapes output; no untrusted HTML is rendered.
- Uploads: JPEG/PNG/WebP only, magic-byte check, 5 MB limit, randomized stored filename, private storage, checksum, `Content-Disposition` on download. Attachments are never served as public URLs.

## Secrets and configuration

- `.env.example` contains no real secrets; `.env` is ignored.
- Provider credentials come from the environment or a secret manager; the database stores only `secret_ref` names.
- Logs and request logs redact credential query parameters; audit logs never store request bodies.
- CI uses throwaway credentials only.

## Headers and transport

- HTTPS is terminated at Nginx in production; `Secure` cookies, HSTS (outside debug), `X-Content-Type-Options`, `X-Frame-Options: DENY`, referrer policy and a restrictive CORS allowlist.
- `DEBUG` must be false in production; `check --deploy` is recommended before release.

## Audit

Authenticated mutations are recorded with actor, action, path-derived resource, IP, user agent and request id. Audit entries are append-only from the application's perspective.

## Threat model (STRIDE, summary)

| Threat | Example | Mitigation |
|---|---|---|
| Spoofing | Stolen session | HttpOnly/Secure cookies, CSRF, rotation, rate limits, HTTPS |
| Tampering | IDOR on complaints | Object-level permissions, server-side validation |
| Repudiation | Admin denies action | Audit log with actor and request id |
| Information disclosure | PII in logs; attachment leak | Redaction, private storage, owner/staff access |
| Denial of service | API flooding | Throttling, pagination, provider timeouts/circuit behaviour |
| Elevation of privilege | Self-assigned admin role | Server-side role checks; no self-grant; audited changes |
| Injection | Malicious input | ORM, serializers, escaping, allow-lists |
| Supply chain | Malicious dependency | Lockfile, Dependabot, pip-audit/npm audit in CI |
| Integrity of data | Fake "live" readings | Provenance + freshness taxonomy; `unavailable`; simulated labels |

## Reporting and residual risk

This is not a certified product. Before production: re-verify provider terms and licences, review data-privacy obligations for the deployment jurisdiction, run `django check --deploy`, perform a penetration test, and enable MFA for administrators (not yet implemented).
