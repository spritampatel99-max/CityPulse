from django.db import models

from apps.cities.models import City, Location
from apps.core.models import TimeStampedModel
from apps.providers.models import ApiProvider


class WeatherObservation(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="weather_observations")
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="weather_observations")
    provider = models.ForeignKey(ApiProvider, on_delete=models.PROTECT, related_name="weather_observations")
    measured_at = models.DateTimeField(null=True, blank=True)
    retrieved_at = models.DateTimeField()
    temperature_c = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    humidity_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    wind_speed_kmh = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    wind_direction_deg = models.SmallIntegerField(null=True, blank=True)
    precipitation_mm = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    rain_probability_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weather_code = models.CharField(max_length=30, blank=True)
    cloud_cover_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pressure_hpa = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    units = models.JSONField(null=True, blank=True)
    data_source = models.CharField(max_length=50, default="provider")
    raw_payload = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["-retrieved_at"]
        indexes = [models.Index(fields=["city", "retrieved_at"])]


class WeatherForecast(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="weather_forecasts")
    provider = models.ForeignKey(ApiProvider, on_delete=models.PROTECT, related_name="weather_forecasts")
    issued_at = models.DateTimeField()
    kind = models.CharField(max_length=10, default="hourly")
    payload = models.JSONField()
    data_source = models.CharField(max_length=50, default="provider")
    retrieved_at = models.DateTimeField()

    class Meta:
        ordering = ["-issued_at"]


class AirQualityStation(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="air_quality_stations")
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="air_quality_stations")
    provider = models.ForeignKey(ApiProvider, on_delete=models.PROTECT, related_name="air_quality_stations")
    name = models.CharField(max_length=255)
    external_id = models.CharField(max_length=150)
    station_type = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    source = models.CharField(max_length=100, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("provider", "external_id")]


class AirQualityObservation(TimeStampedModel):
    station = models.ForeignKey(AirQualityStation, on_delete=models.CASCADE, related_name="observations")
    provider = models.ForeignKey(ApiProvider, on_delete=models.PROTECT, related_name="air_quality_observations")
    parameter = models.CharField(max_length=40)
    value = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    unit = models.CharField(max_length=30, blank=True)
    measured_at = models.DateTimeField()
    retrieved_at = models.DateTimeField()
    quality_flag = models.CharField(max_length=30, blank=True)
    data_source = models.CharField(max_length=50, default="provider")
    raw_payload = models.JSONField(null=True, blank=True)

    class Meta:
        unique_together = [("station", "parameter", "measured_at")]
        indexes = [models.Index(fields=["station", "parameter", "measured_at"])]
