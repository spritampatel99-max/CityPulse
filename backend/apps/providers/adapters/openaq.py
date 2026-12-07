"""OpenAQ v3 air-quality adapter. Requires OPENAQ_API_KEY (never assumed, never logged).

Docs must be re-verified in Phase 0.5. AQI is only reported when the source supplies
it; CityPulse never computes or invents an AQI. Missing pollutants stay missing.
"""
import os
import urllib.parse

from .base import ProviderUnavailable, http_get_json

BASE = "https://api.openaq.org/v3"


def _headers():
    key = os.environ.get("OPENAQ_API_KEY")
    if not key:
        raise ProviderUnavailable("OpenAQ API key not configured (secret reference: OPENAQ_API_KEY).")
    return {"X-API-Key": key}


def fetch_locations(city, provider=None, limit=50):
    if city.latitude is None or city.longitude is None:
        raise ProviderUnavailable("City has no coordinates configured.")
    params = {"coordinates": f"{city.latitude},{city.longitude}", "radius": 25000, "limit": limit}
    return http_get_json(f"{BASE}/locations?{urllib.parse.urlencode(params)}", provider=provider, headers=_headers()).get("results", [])


def fetch_latest(location_id, provider=None):
    return http_get_json(f"{BASE}/locations/{location_id}/latest", provider=provider, headers=_headers()).get("results", [])
