from datetime import timedelta

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.accounts.models import User
from apps.complaints.models import Complaint
from apps.core.freshness import classify
from apps.environment.tasks import sync_air_quality


@pytest.mark.django_db
def test_health(api):
    assert api.get("/api/v1/health/").json()["status"] == "ok"


@pytest.mark.django_db
def test_metrics_endpoint(api):
    response = api.get("/api/v1/metrics")
    assert response.status_code == 200


@pytest.mark.django_db
def test_register_login_me(api):
    response = api.post("/api/v1/auth/register/", {"username": "newcitizen", "email": "new@example.invalid", "password": "A-strong-test-pass-123"}, format="json")
    assert response.status_code == 201
    assert api.post("/api/v1/auth/login/", {"username": "newcitizen", "password": "A-strong-test-pass-123"}, format="json").status_code == 200
    assert api.get("/api/v1/users/me/").json()["username"] == "newcitizen"
    assert api.post("/api/v1/auth/logout/").status_code == 200


@pytest.mark.django_db
def test_login_rejects_bad_password(api, citizen):
    assert api.post("/api/v1/auth/login/", {"username": citizen.username, "password": "wrong"}, format="json").status_code == 401


@pytest.mark.django_db
def test_complaint_workflow(api, citizen, staff, city, category):
    api.force_authenticate(citizen)
    response = api.post("/api/v1/complaints/", {"category": category.id, "title": "Pothole on Main Road", "description": "Large pothole", "city": city.id, "latitude": "28.6139", "longitude": "77.2090"}, format="json")
    assert response.status_code == 201
    complaint_id = response.json()["id"]
    assert response.json()["tracking_number"].startswith("CP-")
    api.force_authenticate(staff)
    for status in ["under_review", "assigned", "in_progress", "resolved"]:
        assert api.patch(f"/api/v1/complaints/{complaint_id}/", {"status": status}, format="json").status_code == 200
    api.force_authenticate(citizen)
    assert api.get(f"/api/v1/complaints/{complaint_id}/history/").status_code == 200
    assert Complaint.objects.get(pk=complaint_id).resolved_at is not None
    assert api.get("/api/v1/notifications/").json()["results"][0]["type"] == "complaint_status"


@pytest.mark.django_db
def test_invalid_status_transition_rejected(api, citizen, staff, city, category):
    api.force_authenticate(citizen)
    complaint_id = api.post("/api/v1/complaints/", {"category": category.id, "title": "Issue", "description": "Details", "city": city.id}, format="json").json()["id"]
    api.force_authenticate(staff)
    assert api.patch(f"/api/v1/complaints/{complaint_id}/", {"status": "resolved"}, format="json").status_code == 400


@pytest.mark.django_db
def test_other_citizen_cannot_modify(api, citizen, city, category):
    api.force_authenticate(citizen)
    complaint_id = api.post("/api/v1/complaints/", {"category": category.id, "title": "Issue", "description": "Details", "city": city.id}, format="json").json()["id"]
    other = User.objects.create_user(username="other", email="other@example.invalid", password="A-strong-test-pass-123")
    api.force_authenticate(other)
    assert api.patch(f"/api/v1/complaints/{complaint_id}/", {"title": "Hijack"}, format="json").status_code == 403


@pytest.mark.django_db
def test_invalid_coordinates(api, citizen, city, category):
    api.force_authenticate(citizen)
    response = api.post("/api/v1/complaints/", {"category": category.id, "title": "Bad pin", "description": "Details", "city": city.id, "latitude": "120.0", "longitude": "77.0"}, format="json")
    assert response.status_code == 400


@pytest.mark.django_db
def test_attachment_validation(api, citizen, city, category, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    api.force_authenticate(citizen)
    complaint_id = api.post("/api/v1/complaints/", {"category": category.id, "title": "Issue", "description": "Details", "city": city.id}, format="json").json()["id"]
    bad = SimpleUploadedFile("note.txt", b"hello", content_type="text/plain")
    assert api.post(f"/api/v1/complaints/{complaint_id}/attachments/", {"file": bad}, format="multipart").status_code == 400
    good = SimpleUploadedFile("photo.png", b"\x89PNG\r\n\x1a\n" + b"0" * 32, content_type="image/png")
    assert api.post(f"/api/v1/complaints/{complaint_id}/attachments/", {"file": good}, format="multipart").status_code == 201


@pytest.mark.django_db
def test_weather_unavailable_is_not_zero(api, city):
    payload = api.get("/api/v1/weather/current/?city=delhi").json()
    assert payload["freshness"] == "unavailable"
    assert payload["data"] is None


@pytest.mark.django_db
def test_freshness_taxonomy():
    now = timezone.now()
    assert classify("weather", "simulated", now)["freshness"] == "simulated"
    assert classify("weather", "provider", now)["freshness"] == "recent"
    assert classify("weather", "provider", now - timedelta(days=1)) == {"freshness": "historical", "stale": True}
    assert classify("weather", "provider", None)["freshness"] == "unavailable"


@pytest.mark.django_db
def test_air_quality_task_without_key_is_unavailable(city, monkeypatch):
    monkeypatch.delenv("OPENAQ_API_KEY", raising=False)
    assert sync_air_quality(city.id)["status"] == "unavailable"
