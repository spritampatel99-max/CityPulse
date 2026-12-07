from django.db import models

from apps.core.models import TimeStampedModel, UUIDModel


class City(UUIDModel, TimeStampedModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=100, unique=True)
    country_code = models.CharField(max_length=2, default="IN")
    country_name = models.CharField(max_length=100, default="India")
    state_region = models.CharField(max_length=100, blank=True)
    timezone = models.CharField(max_length=64, default="Asia/Kolkata")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=7, null=True, blank=True)
    default_language = models.CharField(max_length=10, default="en")
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "cities"
        ordering = ["name"]

    def __str__(self):
        return self.name


class CityZone(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="zones")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=100)
    zone_type = models.CharField(max_length=50, default="district")

    class Meta:
        unique_together = [("city", "slug")]

    def __str__(self):
        return f"{self.city.name} / {self.name}"


class Location(UUIDModel, TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="locations")
    zone = models.ForeignKey(CityZone, null=True, blank=True, on_delete=models.SET_NULL, related_name="locations")
    name = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=512, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=7, null=True, blank=True)
    location_type = models.CharField(max_length=50, default="general")
    source = models.CharField(max_length=100, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["city", "location_type"])]

    def __str__(self):
        return self.name or f"Location {self.pk}"


class Department(TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=100)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=40, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("city", "slug")]

    def __str__(self):
        return f"{self.city.name} / {self.name}"


class PublicFacility(UUIDModel, TimeStampedModel):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="facilities")
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="facilities")
    name = models.CharField(max_length=255)
    facility_type = models.CharField(max_length=80)
    operator = models.CharField(max_length=150, blank=True)
    source = models.CharField(max_length=100, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["city", "facility_type"])]
