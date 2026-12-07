from django.db import models

from apps.cities.models import City, Location
from apps.core.models import TimeStampedModel, UUIDModel


class EmergencyService(UUIDModel, TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="emergency_services")
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="emergency_services")
    name = models.CharField(max_length=255)
    service_type = models.CharField(max_length=50)
    phone = models.CharField(max_length=40, blank=True)
    phone_verified = models.BooleanField(default=False)
    hours = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=512, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=7, null=True, blank=True)
    source = models.CharField(max_length=100, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["service_type", "name"]
        indexes = [models.Index(fields=["city", "service_type"])]
