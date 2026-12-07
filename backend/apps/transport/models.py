from django.db import models

from apps.cities.models import City, Location
from apps.core.models import TimeStampedModel, UUIDModel
from apps.providers.models import ApiProvider


class TransportAgency(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="transport_agencies")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=100)
    gtfs_schedule_url = models.CharField(max_length=500, blank=True)
    gtfs_realtime_url = models.CharField(max_length=500, blank=True)
    license = models.CharField(max_length=150, blank=True)
    source = models.CharField(max_length=100, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("city", "slug")]
        verbose_name_plural = "transport agencies"


class TransportRoute(TimeStampedModel):
    agency = models.ForeignKey(TransportAgency, on_delete=models.CASCADE, related_name="routes")
    external_id = models.CharField(max_length=150)
    short_name = models.CharField(max_length=50, blank=True)
    long_name = models.CharField(max_length=255, blank=True)
    route_type = models.CharField(max_length=30, default="bus")
    color = models.CharField(max_length=20, blank=True)
    source = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = [("agency", "external_id")]


class TransportStop(UUIDModel, TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="transport_stops")
    agency = models.ForeignKey(TransportAgency, null=True, blank=True, on_delete=models.SET_NULL, related_name="stops")
    external_id = models.CharField(max_length=150, blank=True)
    name = models.CharField(max_length=255)
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="transport_stops")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=7, null=True, blank=True)
    stop_type = models.CharField(max_length=30, default="bus_stop")
    wheelchair_accessible = models.BooleanField(null=True, blank=True)
    source = models.CharField(max_length=100, blank=True)

    class Meta:
        indexes = [models.Index(fields=["city", "stop_type"])]


class TransportTrip(TimeStampedModel):
    route = models.ForeignKey(TransportRoute, on_delete=models.CASCADE, related_name="trips")
    agency = models.ForeignKey(TransportAgency, on_delete=models.CASCADE, related_name="trips")
    external_id = models.CharField(max_length=150)
    service_id = models.CharField(max_length=100, blank=True)
    headsign = models.CharField(max_length=255, blank=True)
    direction_id = models.SmallIntegerField(null=True, blank=True)

    class Meta:
        unique_together = [("agency", "external_id")]


class TransportStopTime(TimeStampedModel):
    trip = models.ForeignKey(TransportTrip, on_delete=models.CASCADE, related_name="stop_times")
    stop = models.ForeignKey(TransportStop, on_delete=models.CASCADE, related_name="stop_times")
    stop_sequence = models.PositiveIntegerField()
    arrival_time = models.CharField(max_length=8, blank=True)
    departure_time = models.CharField(max_length=8, blank=True)

    class Meta:
        unique_together = [("trip", "stop_sequence")]
        indexes = [models.Index(fields=["stop"])]


class TransportCalendar(TimeStampedModel):
    agency = models.ForeignKey(TransportAgency, on_delete=models.CASCADE, related_name="calendars")
    service_id = models.CharField(max_length=100)
    monday = models.BooleanField(default=False)
    tuesday = models.BooleanField(default=False)
    wednesday = models.BooleanField(default=False)
    thursday = models.BooleanField(default=False)
    friday = models.BooleanField(default=False)
    saturday = models.BooleanField(default=False)
    sunday = models.BooleanField(default=False)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        unique_together = [("agency", "service_id")]


class TransportAlert(TimeStampedModel):
    agency = models.ForeignKey(TransportAgency, on_delete=models.CASCADE, related_name="alerts")
    external_id = models.CharField(max_length=150, blank=True)
    alert_type = models.CharField(max_length=50, default="service")
    title = models.CharField(max_length=255)
    body = models.TextField(blank=True)
    severity = models.CharField(max_length=20, default="info")
    effective_from = models.DateTimeField(null=True, blank=True)
    effective_to = models.DateTimeField(null=True, blank=True)
    route_ids = models.JSONField(null=True, blank=True)
    source = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["-effective_from"]


class TrafficObservation(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="traffic_observations")
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="traffic_observations")
    provider = models.ForeignKey(ApiProvider, on_delete=models.PROTECT, related_name="traffic_observations")
    road_name = models.CharField(max_length=255, blank=True)
    segment_ref = models.CharField(max_length=150, blank=True)
    observed_at = models.DateTimeField()
    congestion_level = models.CharField(max_length=30, blank=True)
    speed_kmh = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    volume = models.IntegerField(null=True, blank=True)
    incident_type = models.CharField(max_length=50, blank=True)
    source = models.CharField(max_length=100, blank=True)
    data_source = models.CharField(max_length=50, default="provider")
    raw_payload = models.JSONField(null=True, blank=True)
    retrieved_at = models.DateTimeField()

    class Meta:
        ordering = ["-observed_at"]
        indexes = [models.Index(fields=["city", "observed_at"])]
