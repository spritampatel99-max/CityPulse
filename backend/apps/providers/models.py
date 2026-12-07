from django.db import models

from apps.core.models import TimeStampedModel


class ApiProvider(TimeStampedModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=100, unique=True)
    category = models.CharField(max_length=50)
    base_url = models.CharField(max_length=500, blank=True)
    auth_type = models.CharField(max_length=30, default="none")
    secret_ref = models.CharField(max_length=150, blank=True)
    license = models.CharField(max_length=150, blank=True)
    attribution = models.CharField(max_length=512, blank=True)
    rate_limit_notes = models.CharField(max_length=512, blank=True)
    cache_ttl_seconds = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ApiSyncJob(TimeStampedModel):
    provider = models.ForeignKey(ApiProvider, on_delete=models.CASCADE, related_name="sync_jobs")
    job_name = models.CharField(max_length=100)
    schedule = models.CharField(max_length=100, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_status = models.CharField(max_length=30, blank=True)
    last_error = models.TextField(blank=True)
    records_processed = models.PositiveIntegerField(default=0)
    next_run_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("provider", "job_name")]
        ordering = ["provider", "job_name"]

    def __str__(self):
        return f"{self.provider.slug}:{self.job_name}"


class ApiRequestLog(models.Model):
    provider = models.ForeignKey(ApiProvider, null=True, blank=True, on_delete=models.SET_NULL, related_name="request_logs")
    sync_job = models.ForeignKey(ApiSyncJob, null=True, blank=True, on_delete=models.SET_NULL, related_name="request_logs")
    method = models.CharField(max_length=10, default="GET")
    url_redacted = models.CharField(max_length=512)
    status_code = models.SmallIntegerField(null=True, blank=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    error_code = models.CharField(max_length=50, blank=True)
    error_message = models.CharField(max_length=512, blank=True)
    request_at = models.DateTimeField()
    response_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-request_at"]
        indexes = [models.Index(fields=["provider", "request_at"]), models.Index(fields=["status_code"])]
