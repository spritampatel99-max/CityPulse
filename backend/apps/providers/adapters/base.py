"""Provider adapter foundation: timeouts, retries with backoff, redacted logging.

External API failures never crash the application; callers surface 'unavailable'.
No credentials are ever logged or returned to clients.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime

from django.utils import timezone

from apps.providers.models import ApiRequestLog

USER_AGENT = "CityPulse/1.0 (smart city platform; contact: admin@citypulse.example)"


class ProviderUnavailable(Exception):
    """Raised when a provider cannot be reached or has no usable data."""


@dataclass
class ProviderResult:
    data: dict
    retrieved_at: datetime
    measured_at: datetime | None = None
    attribution: str = ""
    license: str = ""
    extra: dict = field(default_factory=dict)


def redact_url(url):
    parsed = urllib.parse.urlsplit(url)
    query = urllib.parse.parse_qsl(parsed.query)
    safe = [(k, "REDACTED" if k.lower() in {"api_key", "apikey", "key", "token"} else v) for k, v in query]
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urllib.parse.urlencode(safe), ""))


def http_get_json(url, provider=None, sync_job=None, timeout=10, retries=2, headers=None):
    last_error = None
    request_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        request_headers.update(headers)
    for attempt in range(retries + 1):
        started = time.monotonic()
        request_at = timezone.now()
        try:
            request = urllib.request.Request(url, headers=request_headers)
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            ApiRequestLog.objects.create(provider=provider, sync_job=sync_job, url_redacted=redact_url(url), status_code=200, latency_ms=int((time.monotonic() - started) * 1000), request_at=request_at, response_at=timezone.now())
            return payload
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}"
            ApiRequestLog.objects.create(provider=provider, sync_job=sync_job, url_redacted=redact_url(url), status_code=exc.code, latency_ms=int((time.monotonic() - started) * 1000), error_code="http_error", error_message=last_error, request_at=request_at, response_at=timezone.now())
            if exc.code in {400, 401, 403, 404}:
                raise ProviderUnavailable(last_error) from exc
        except Exception as exc:
            last_error = exc.__class__.__name__
            ApiRequestLog.objects.create(provider=provider, sync_job=sync_job, url_redacted=redact_url(url), latency_ms=int((time.monotonic() - started) * 1000), error_code="network_error", error_message=last_error, request_at=request_at, response_at=timezone.now())
        time.sleep(min(2 ** attempt, 8))
    raise ProviderUnavailable(f"Provider request failed after retries: {last_error}")
