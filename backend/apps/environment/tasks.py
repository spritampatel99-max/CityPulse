"""Scheduled provider sync. Failures are recorded honestly; no data is ever invented."""
from celery import shared_task
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.cities.models import City
from apps.providers.adapters.base import ProviderUnavailable
from apps.providers.adapters.open_meteo import fetch_current_weather, fetch_forecast
from apps.providers.adapters.openaq import fetch_latest, fetch_locations
from apps.providers.models import ApiProvider, ApiSyncJob

from .models import AirQualityObservation, AirQualityStation, WeatherForecast, WeatherObservation


def _job(provider_slug, provider_defaults, job_name):
    provider, _ = ApiProvider.objects.get_or_create(slug=provider_slug, defaults=provider_defaults)
    job, _ = ApiSyncJob.objects.get_or_create(provider=provider, job_name=job_name)
    return provider, job


def _finish(job, status, error=""):
    job.last_run_at = timezone.now()
    job.last_status = status
    job.last_error = error
    if status == "success":
        job.last_success_at = timezone.now()
    job.save(update_fields=["last_run_at", "last_status", "last_error", "last_success_at"])


@shared_task
def sync_weather(city_id):
    city = City.objects.filter(pk=city_id, is_active=True).first()
    if city is None or city.latitude is None or city.longitude is None:
        return {"status": "unavailable", "reason": "City not found or missing coordinates."}
    provider, job = _job("open-meteo", {"name": "Open-Meteo", "category": "weather", "base_url": "https://api.open-meteo.com", "license": "CC BY 4.0 (verify)", "attribution": "Weather data by Open-Meteo.com"}, "weather-sync")
    try:
        current = fetch_current_weather(city.latitude, city.longitude, provider=provider)
        data = current.data
        WeatherObservation.objects.create(city=city, provider=provider, measured_at=current.measured_at, retrieved_at=current.retrieved_at, temperature_c=data.get("temperature_c"), humidity_percent=data.get("humidity_percent"), wind_speed_kmh=data.get("wind_speed_kmh"), wind_direction_deg=data.get("wind_direction_deg"), precipitation_mm=data.get("precipitation_mm"), weather_code=data.get("weather_code") or "", cloud_cover_percent=data.get("cloud_cover_percent"), pressure_hpa=data.get("pressure_hpa"), units=data.get("units"), data_source="provider", raw_payload=data.get("raw"))
        forecast = fetch_forecast(city.latitude, city.longitude, hourly="temperature_2m,precipitation_probability", daily="temperature_2m_max,temperature_2m_min,precipitation_sum", provider=provider)
        WeatherForecast.objects.create(city=city, provider=provider, issued_at=timezone.now(), kind="mixed", payload={"hourly": forecast.data.get("hourly"), "daily": forecast.data.get("daily"), "units": {"hourly": forecast.data.get("hourly_units"), "daily": forecast.data.get("daily_units")}}, data_source="provider", retrieved_at=forecast.retrieved_at)
        _finish(job, "success")
        return {"status": "success", "records": 2}
    except ProviderUnavailable as exc:
        _finish(job, "failed", str(exc))
        return {"status": "unavailable", "reason": str(exc)}


@shared_task
def sync_air_quality(city_id):
    city = City.objects.filter(pk=city_id, is_active=True).first()
    if city is None:
        return {"status": "unavailable", "reason": "City not found."}
    provider, job = _job("openaq", {"name": "OpenAQ", "category": "air_quality", "base_url": "https://api.openaq.org/v3", "auth_type": "header", "secret_ref": "OPENAQ_API_KEY", "license": "Per-source license (verify)", "attribution": "Air quality data by OpenAQ and its data providers"}, "air-quality-sync")
    try:
        locations = fetch_locations(city, provider=provider)
        records = 0
        for entry in locations[:10]:
            station, _ = AirQualityStation.objects.get_or_create(provider=provider, external_id=str(entry.get("id")), defaults={"city": city, "name": entry.get("name") or f"OpenAQ station {entry.get('id')}", "source": "OpenAQ"})
            # OpenAQ v3 latest measurements reference sensorsId; the parameter
            # name and unit live on the location's sensors list.
            sensors = {sensor.get("id"): (sensor.get("parameter") or {}) for sensor in entry.get("sensors") or []}
            for result in fetch_latest(entry.get("id"), provider=provider):
                parameter_info = sensors.get(result.get("sensorsId"), {})
                inline = result.get("parameter")
                inline_name = inline.get("name") if isinstance(inline, dict) else inline
                parameter = parameter_info.get("name") or inline_name
                measured_at = parse_datetime(((result.get("datetime") or {}).get("utc") or "")) if isinstance(result.get("datetime"), dict) else None
                if not parameter or measured_at is None:
                    continue
                AirQualityObservation.objects.update_or_create(station=station, parameter=parameter, measured_at=measured_at, defaults={"provider": provider, "value": result.get("value"), "unit": result.get("unit") or parameter_info.get("units") or "", "retrieved_at": timezone.now(), "data_source": "provider", "raw_payload": result})
                records += 1
        _finish(job, "success")
        return {"status": "success", "records": records, "stations": min(len(locations), 10)}
    except ProviderUnavailable as exc:
        _finish(job, "failed", str(exc))
        return {"status": "unavailable", "reason": str(exc)}
