import os
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.cities.models import City, Department, Location
from apps.complaints.models import ComplaintCategory
from apps.environment.models import AirQualityObservation, AirQualityStation, WeatherObservation
from apps.events.models import Announcement, CityEvent
from apps.providers.models import ApiProvider
from apps.transport.models import TrafficObservation


class Command(BaseCommand):
    help = "Seed structural data (Delhi, departments, categories). Optionally insert clearly-labelled simulated demo data."

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true", help="Insert simulated demonstration data, clearly labelled as simulated.")
        parser.add_argument("--admin", action="store_true", help="Create an administrator if DEMO_ADMIN_PASSWORD is set. Never hardcodes credentials.")

    def handle(self, *args, **options):
        city, _ = City.objects.get_or_create(slug="delhi", defaults={"name": "Delhi", "country_code": "IN", "country_name": "India", "state_region": "Delhi", "timezone": "Asia/Kolkata", "latitude": Decimal("28.6139"), "longitude": Decimal("77.2090")})
        for name, slug in [("Public Works", "public-works"), ("Sanitation", "sanitation"), ("Water", "water"), ("Electricity", "electricity"), ("Transport", "transport")]:
            Department.objects.get_or_create(city=city, slug=slug, defaults={"name": name})
        for name, slug in [("Pothole", "pothole"), ("Garbage", "garbage"), ("Water leakage", "water-leakage"), ("Streetlight", "streetlight"), ("Damaged infrastructure", "infrastructure"), ("Drainage", "drainage"), ("Road damage", "road-damage"), ("Other", "other")]:
            ComplaintCategory.objects.get_or_create(slug=slug, defaults={"name": name})
        if options["admin"]:
            password = os.environ.get("DEMO_ADMIN_PASSWORD")
            if not password:
                self.stderr.write("DEMO_ADMIN_PASSWORD is not set; no administrator was created.")
            else:
                admin, created = User.objects.get_or_create(username=os.environ.get("DEMO_ADMIN_USERNAME", "admin"), defaults={"email": os.environ.get("DEMO_ADMIN_EMAIL", "admin@example.invalid"), "role": "super_admin", "is_staff": True, "is_superuser": True, "city": city})
                if created:
                    admin.set_password(password)
                    admin.save()
                    self.stdout.write("Administrator created from environment variables.")
        if options["demo"]:
            provider, _ = ApiProvider.objects.get_or_create(slug="demo-simulated", defaults={"name": "Simulated demo data", "category": "demo", "attribution": "Simulated demonstration data - not live", "license": "Demo only"})
            location, _ = Location.objects.get_or_create(city=city, name="Demo location", defaults={"latitude": Decimal("28.6139"), "longitude": Decimal("77.2090"), "location_type": "general"})
            WeatherObservation.objects.create(city=city, location=location, provider=provider, retrieved_at=timezone.now(), temperature_c=Decimal("31.4"), humidity_percent=Decimal("48.0"), wind_speed_kmh=Decimal("12.5"), weather_code="demo", data_source="simulated")
            station, _ = AirQualityStation.objects.get_or_create(provider=provider, external_id="demo-station", defaults={"city": city, "location": location, "name": "Simulated monitoring station", "source": "Demo"})
            for parameter, value, unit in [("pm25", Decimal("42.0"), "µg/m³"), ("pm10", Decimal("88.0"), "µg/m³"), ("no2", Decimal("21.0"), "ppb")]:
                AirQualityObservation.objects.create(station=station, provider=provider, parameter=parameter, value=value, unit=unit, measured_at=timezone.now(), retrieved_at=timezone.now(), data_source="simulated")
            TrafficObservation.objects.create(city=city, location=location, provider=provider, road_name="Demo road", observed_at=timezone.now(), congestion_level="moderate", speed_kmh=Decimal("24.0"), data_source="simulated", retrieved_at=timezone.now())
            CityEvent.objects.create(city=city, title="Demo community event", description="Simulated sample event.", category="community", start_at=timezone.now() + timedelta(days=3), location=location)
            Announcement.objects.create(city=city, title="Demo announcement", body="This is simulated demonstration content, not a live city notice.", published_at=timezone.now(), severity="info")
            self.stdout.write("Simulated demo data inserted. Every record is labelled data_source=simulated.")
        self.stdout.write(self.style.SUCCESS("Seed complete."))
