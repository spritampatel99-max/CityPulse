import uuid

from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    class Meta:
        abstract = True


class SystemSetting(TimeStampedModel):
    key = models.CharField(max_length=150, unique=True)
    value = models.JSONField(null=True, blank=True)
    value_type = models.CharField(max_length=30, default="json")
    description = models.CharField(max_length=512, blank=True)
    is_secret_ref = models.BooleanField(default=False)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="settings_updated")

    class Meta:
        ordering = ["key"]

    def __str__(self):
        return self.key
