import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.cities.models import City
from apps.complaints.models import ComplaintCategory


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def city(db):
    return City.objects.create(name="Delhi", slug="delhi", latitude=28.6139, longitude=77.2090)


@pytest.fixture
def category(db):
    return ComplaintCategory.objects.create(name="Pothole", slug="pothole")


@pytest.fixture
def citizen(db):
    return User.objects.create_user(username="citizen1", email="citizen1@example.invalid", password="A-strong-test-pass-123")


@pytest.fixture
def staff(db, city):
    return User.objects.create_user(username="staff1", email="staff1@example.invalid", password="A-strong-test-pass-123", role="department_staff", city=city)
