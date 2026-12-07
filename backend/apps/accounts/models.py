from django.contrib.auth.models import AbstractUser
from django.db import models

ROLE_CHOICES = [("citizen", "Citizen"), ("moderator", "Moderator"), ("department_staff", "Department staff"), ("department_lead", "Department lead"), ("city_admin", "City administrator"), ("super_admin", "Super administrator")]


class User(AbstractUser):
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="citizen")
    city = models.ForeignKey("cities.City", null=True, blank=True, on_delete=models.SET_NULL, related_name="users")
    department = models.ForeignKey("cities.Department", null=True, blank=True, on_delete=models.SET_NULL, related_name="users")
    email_verified_at = models.DateTimeField(null=True, blank=True)
    last_login_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def is_admin(self):
        return self.is_superuser or self.role in {"city_admin", "super_admin"}


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name="profile")
    display_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    avatar_url = models.CharField(max_length=500, blank=True)
    preferred_language = models.CharField(max_length=10, default="en")
    timezone = models.CharField(max_length=64, default="Asia/Kolkata")
    notification_prefs = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
