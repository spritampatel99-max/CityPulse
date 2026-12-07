from rest_framework import serializers, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.freshness import classify
from apps.core.utils import resolve_city

from .models import TrafficObservation, TransportAlert, TransportRoute, TransportStop, TransportStopTime


class RouteSerializer(serializers.ModelSerializer):
    agency_name = serializers.CharField(source="agency.name", read_only=True)

    class Meta:
        model = TransportRoute
        fields = ["id", "agency_name", "external_id", "short_name", "long_name", "route_type", "color", "source"]


class StopSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransportStop
        fields = ["id", "uuid", "city", "name", "external_id", "latitude", "longitude", "stop_type", "wheelchair_accessible", "source"]


class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransportAlert
        fields = ["id", "title", "body", "severity", "alert_type", "effective_from", "effective_to", "source"]


class RouteViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TransportRoute.objects.select_related("agency").order_by("short_name")
    serializer_class = RouteSerializer
    filterset_fields = ["agency", "route_type"]
    search_fields = ["short_name", "long_name"]


class StopViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TransportStop.objects.select_related("city").order_by("name")
    serializer_class = StopSerializer
    filterset_fields = ["city", "stop_type"]
    search_fields = ["name"]


class AlertViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TransportAlert.objects.select_related("agency").order_by("-effective_from")
    serializer_class = AlertSerializer
    filterset_fields = ["agency", "severity"]


class ScheduleView(APIView):
    def get(self, request):
        stop = request.query_params.get("stop_id")
        route = request.query_params.get("route_id")
        queryset = TransportStopTime.objects.select_related("trip__route", "stop").order_by("departure_time")
        if stop:
            queryset = queryset.filter(stop_id=stop)
        if route:
            queryset = queryset.filter(trip__route_id=route)
        items = [{"stop": row.stop.name, "route": row.trip.route.short_name or row.trip.route.long_name, "headsign": row.trip.headsign, "arrival_time": row.arrival_time, "departure_time": row.departure_time} for row in queryset[:100]]
        if not items:
            return Response({"freshness": "unavailable", "data": [], "reason": "No verified schedule data imported yet."})
        return Response({"freshness": "historical", "data": items, "note": "GTFS Schedule data is static until updated; it is not live vehicle tracking."})


class VehiclePositionsView(APIView):
    def get(self, request):
        return Response({"freshness": "unavailable", "data": None, "reason": "No verified GTFS-Realtime feed configured. CityPulse does not claim live transit without a verified feed."})


class TrafficCurrentView(APIView):
    def get(self, request):
        city = resolve_city(request)
        if city is None:
            return Response({"freshness": "unavailable", "data": None, "reason": "No active city configured."})
        observation = TrafficObservation.objects.filter(city=city).select_related("provider").order_by("-observed_at").first()
        if observation is None:
            return Response({"freshness": "unavailable", "data": None, "reason": "No verified traffic source configured. Historical or clearly labelled demonstration data is shown instead."})
        meta = classify("traffic", observation.data_source, observation.retrieved_at)
        return Response({"freshness": meta["freshness"], "stale": meta["stale"], "provider": observation.provider.name, "observed_at": observation.observed_at, "data": {"road_name": observation.road_name, "congestion_level": observation.congestion_level, "speed_kmh": observation.speed_kmh, "incident_type": observation.incident_type}})


class TrafficHistoryView(viewsets.ReadOnlyModelViewSet):
    class TrafficSerializer(serializers.ModelSerializer):
        provider_name = serializers.CharField(source="provider.name", read_only=True)

        class Meta:
            model = TrafficObservation
            fields = ["id", "road_name", "congestion_level", "speed_kmh", "observed_at", "retrieved_at", "data_source", "provider_name"]

    queryset = TrafficObservation.objects.select_related("provider").order_by("-observed_at")
    serializer_class = TrafficSerializer
    filterset_fields = ["congestion_level"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get("city"):
            city = resolve_city(self.request)
            queryset = queryset.filter(city=city) if city else queryset.none()
        return queryset
