from django.conf import settings
from django.db import models

from apps.cities.models import City, Department, Location
from apps.core.models import TimeStampedModel, UUIDModel

STATUS_CHOICES = [("submitted", "Submitted"), ("under_review", "Under review"), ("assigned", "Assigned"), ("in_progress", "In progress"), ("resolved", "Resolved"), ("rejected", "Rejected"), ("closed", "Closed")]


class ComplaintCategory(TimeStampedModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    department_hint = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="category_hints")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "complaint categories"

    def __str__(self):
        return self.name


class Complaint(UUIDModel, TimeStampedModel):
    tracking_number = models.CharField(max_length=32, unique=True)
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name="complaints")
    citizen = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="complaints")
    category = models.ForeignKey(ComplaintCategory, on_delete=models.PROTECT, related_name="complaints")
    title = models.CharField(max_length=255)
    description = models.TextField()
    address = models.CharField(max_length=512, blank=True)
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.SET_NULL, related_name="complaints")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=7, null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="submitted")
    priority = models.CharField(max_length=20, default="normal")
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="complaints")
    assigned_staff = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_complaints")
    duplicate_of = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="duplicates")
    source = models.CharField(max_length=50, default="citizen")
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["city", "status", "created_at"]), models.Index(fields=["citizen"]), models.Index(fields=["department", "status"])]

    def __str__(self):
        return self.tracking_number


class ComplaintAttachment(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="attachments")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="complaint_uploads")
    storage_key = models.CharField(max_length=512)
    original_filename = models.CharField(max_length=255)
    stored_filename = models.CharField(max_length=255)
    mime_type = models.CharField(max_length=127)
    size_bytes = models.PositiveIntegerField()
    checksum = models.CharField(max_length=64)
    scan_status = models.CharField(max_length=30, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ComplaintAssignment(TimeStampedModel):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="assignments")
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="complaint_assignments")
    staff = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="complaint_assignments")
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assignments_made")
    assigned_at = models.DateTimeField()
    unassigned_at = models.DateTimeField(null=True, blank=True)


class ComplaintStatusHistory(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="status_history")
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="status_changes")
    note = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "complaint status history"


class ComplaintComment(TimeStampedModel):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="complaint_comments")
    body = models.TextField()
    is_internal = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
