from django.conf import settings
from django.db import models

from apps.cities.models import City, Department, Location
from apps.core.models import TimeStampedModel, UUIDModel


class CityEvent(UUIDModel, TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="events")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=80, default="community")
    start_at = models.DateTimeField()
    end_at = models.DateTimeField(null=True, blank=True)
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="events")
    address = models.CharField(max_length=512, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=7, null=True, blank=True)
    organizer = models.CharField(max_length=150, blank=True)
    source = models.CharField(max_length=100, blank=True)
    external_id = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(max_length=30, default="scheduled")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="events_created")

    class Meta:
        ordering = ["start_at"]
        indexes = [models.Index(fields=["city", "start_at", "status"]), models.Index(fields=["source", "external_id"])]


class Announcement(UUIDModel, TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="announcements")
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="announcements")
    title = models.CharField(max_length=255)
    body = models.TextField()
    severity = models.CharField(max_length=20, default="info")
    published_at = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)
    audience = models.CharField(max_length=30, default="public")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="announcements_created")

    class Meta:
        ordering = ["-published_at"]
