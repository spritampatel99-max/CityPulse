"""Open-Meteo weather adapter (no API key for non-commercial use; verify terms).

API facts here follow my knowledge of the docs and must be re-verified in Phase 0.5.
Missing values from the provider stay missing (None); they are never turned into zero.
"""
import urllib.parse

from django.utils import timezone

from .base import ProviderResult, http_get_json


def _url(base, lat, lon, extra):
    params = {"latitude": lat, "longitude": lon, "timezone": "auto"}
    params.update(extra)
    return f"{base}?{urllib.parse.urlencode(params)}"


def fetch_current_weather(lat, lon, provider=None):
    url = _url("https://api.open-meteo.com/v1/forecast", lat, lon, {"current": "temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,precipitation,rain,weather_code,cloud_cover,pressure_msl", "wind_speed_unit": "kmh"})
    payload = http_get_json(url, provider=provider)
    current = payload.get("current") or {}
    units = payload.get("current_units") or {}
    return ProviderResult(data={"temperature_c": current.get("temperature_2m"), "humidity_percent": current.get("relative_humidity_2m"), "wind_speed_kmh": current.get("wind_speed_10m"), "wind_direction_deg": current.get("wind_direction_10m"), "precipitation_mm": current.get("precipitation"), "rain_mm": current.get("rain"), "weather_code": str(current.get("weather_code")) if current.get("weather_code") is not None else None, "cloud_cover_percent": current.get("cloud_cover"), "pressure_hpa": current.get("pressure_msl"), "units": units, "timezone": payload.get("timezone"), "raw": current}, retrieved_at=timezone.now(), measured_at=None, attribution="Weather data by Open-Meteo.com", license="CC BY 4.0 (non-commercial; verify current terms)")


def fetch_forecast(lat, lon, hourly=None, daily=None, provider=None):
    extra = {}
    if hourly:
        extra["hourly"] = hourly
    if daily:
        extra["daily"] = daily
    url = _url("https://api.open-meteo.com/v1/forecast", lat, lon, extra)
    payload = http_get_json(url, provider=provider)
    return ProviderResult(data={"hourly": payload.get("hourly"), "daily": payload.get("daily"), "hourly_units": payload.get("hourly_units"), "daily_units": payload.get("daily_units"), "timezone": payload.get("timezone")}, retrieved_at=timezone.now(), attribution="Weather data by Open-Meteo.com", license="CC BY 4.0 (non-commercial; verify current terms)")
