from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from apps.core.freshness import classify
from apps.core.permissions import IsAdminRole

from .models import City, CityZone, Department, Location, PublicFacility


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ["id", "uuid", "name", "slug", "country_code", "state_region", "timezone", "latitude", "longitude", "is_active"]


class CityZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = CityZone
        fields = ["id", "city", "name", "slug", "zone_type"]


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "uuid", "city", "zone", "name", "address", "latitude", "longitude", "location_type", "source", "verified_at"]


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "city", "name", "slug", "contact_email", "contact_phone", "is_active"]


class PublicFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = PublicFacility
        fields = ["id", "uuid", "city", "location", "name", "facility_type", "operator", "source", "verified_at"]


def card(kind, observation, summary):
    if observation is None:
        return {"freshness": "unavailable", "data": None, "reason": f"No {kind} data stored yet."}
    meta = classify(kind, observation.data_source, observation.retrieved_at)
    return {"freshness": meta["freshness"], "stale": meta["stale"], "provider": observation.provider.name, "attribution": observation.provider.attribution, "measured_at": getattr(observation, "measured_at", None), "retrieved_at": observation.retrieved_at, "data": summary}


class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.order_by("name")
    serializer_class = CitySerializer
    filterset_fields = ["slug", "country_code", "is_active"]

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAdminRole()]
        return [AllowAny()]

    @action(detail=True, methods=["get"])
    def overview(self, request, pk=None):
        from apps.complaints.models import Complaint
        from apps.environment.models import AirQualityStation, WeatherObservation
        from apps.events.models import Announcement, CityEvent
        from apps.transport.models import TrafficObservation, TransportStop

        city = self.get_object()
        weather = WeatherObservation.objects.filter(city=city).select_related("provider").order_by("-retrieved_at").first()
        aq_stations = AirQualityStation.objects.filter(city=city, is_active=True).count()
        traffic = TrafficObservation.objects.filter(city=city).select_related("provider").order_by("-observed_at").first()
        complaints = Complaint.objects.filter(city=city)
        total = complaints.count()
        resolved = complaints.filter(status="resolved").count()
        announcements = Announcement.objects.filter(city=city, published_at__lte=timezone.now()).order_by("-published_at")[:5]
        events = CityEvent.objects.filter(city=city, start_at__gte=timezone.now()).order_by("start_at")[:5]
        return Response({
            "city": CitySerializer(city).data,
            "center": {"latitude": city.latitude, "longitude": city.longitude},
            "cards": {
                "weather": card("weather", weather, {"temperature_c": weather.temperature_c if weather else None, "humidity_percent": weather.humidity_percent if weather else None, "wind_speed_kmh": weather.wind_speed_kmh if weather else None}),
                "air_quality": {"freshness": "unavailable" if aq_stations == 0 else "recent", "stations": aq_stations, "note": "AQI is shown only when supplied by the source. No monitor is assumed at every location."},
                "traffic": card("traffic", traffic, {"congestion_level": traffic.congestion_level if traffic else None, "speed_kmh": traffic.speed_kmh if traffic else None}),
            },
            "announcements": [{"id": a.id, "title": a.title, "severity": a.severity, "published_at": a.published_at} for a in announcements],
            "events": [{"id": e.id, "title": e.title, "start_at": e.start_at, "category": e.category} for e in events],
            "complaints": {"total": total, "resolved": resolved, "resolution_rate": round(resolved / total, 3) if total else None, "note": "Counts only reflect reports recorded in CityPulse."},
            "map": {"air_quality_stations": aq_stations, "transport_stops": TransportStop.objects.filter(city=city).count()},
        })


class LocationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Location.objects.select_related("city").order_by("name")
    serializer_class = LocationSerializer
    filterset_fields = ["city", "location_type", "zone"]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        try:
            if params.get("min_lat"):
                queryset = queryset.filter(latitude__gte=params["min_lat"])
            if params.get("max_lat"):
                queryset = queryset.filter(latitude__lte=params["max_lat"])
            if params.get("min_lon"):
                queryset = queryset.filter(longitude__gte=params["min_lon"])
            if params.get("max_lon"):
                queryset = queryset.filter(longitude__lte=params["max_lon"])
        except (TypeError, ValueError):
            return queryset.none()
        return queryset


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.order_by("name")
    serializer_class = DepartmentSerializer
    filterset_fields = ["city", "is_active"]

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAdminRole()]
        return [AllowAny()]


class PublicFacilityViewSet(viewsets.ModelViewSet):
    queryset = PublicFacility.objects.select_related("location").order_by("name")
    serializer_class = PublicFacilitySerializer
    filterset_fields = ["city", "facility_type"]

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAdminRole()]
        return [AllowAny()]
