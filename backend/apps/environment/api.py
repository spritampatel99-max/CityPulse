from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.freshness import classify
from apps.core.utils import resolve_city

from .models import AirQualityObservation, AirQualityStation, WeatherForecast, WeatherObservation
from .serializers import AirQualityObservationSerializer, AirQualityStationSerializer, WeatherObservationSerializer


def unavailable(kind, reason):
    return {"freshness": "unavailable", "kind": kind, "data": None, "reason": reason}


def weather_payload(observation):
    provider = observation.provider
    meta = classify("weather", observation.data_source, observation.retrieved_at)
    return {"freshness": meta["freshness"], "stale": meta["stale"], "kind": "weather", "data": WeatherObservationSerializer(observation).data, "provider": {"name": provider.name, "slug": provider.slug, "license": provider.license, "attribution": provider.attribution}, "measured_at": observation.measured_at, "retrieved_at": observation.retrieved_at}


class WeatherCurrentView(APIView):
    def get(self, request):
        city = resolve_city(request)
        if city is None:
            return Response(unavailable("weather", "No active city configured."))
        observation = WeatherObservation.objects.filter(city=city).select_related("provider").order_by("-retrieved_at").first()
        if observation is None:
            return Response(unavailable("weather", "No weather observations stored yet. Configure a provider and run the sync job."))
        return Response(weather_payload(observation))


class WeatherForecastView(APIView):
    def get(self, request):
        city = resolve_city(request)
        if city is None:
            return Response(unavailable("weather_forecast", "No active city configured."))
        forecast = WeatherForecast.objects.filter(city=city).select_related("provider").order_by("-issued_at").first()
        if forecast is None:
            return Response(unavailable("weather_forecast", "No forecast stored yet. Configure a provider and run the sync job."))
        meta = classify("weather", forecast.data_source, forecast.retrieved_at)
        return Response({"freshness": meta["freshness"], "stale": meta["stale"], "kind": "weather_forecast", "data": forecast.payload, "provider": forecast.provider.name, "issued_at": forecast.issued_at, "retrieved_at": forecast.retrieved_at})


class WeatherHistoryView(ListAPIView):
    serializer_class = WeatherObservationSerializer

    def get_queryset(self):
        city = resolve_city(self.request)
        queryset = WeatherObservation.objects.select_related("provider").order_by("-retrieved_at")
        if city is None:
            return queryset.none()
        queryset = queryset.filter(city=city)
        start, end = self.request.query_params.get("start"), self.request.query_params.get("end")
        if start:
            queryset = queryset.filter(retrieved_at__gte=start)
        if end:
            queryset = queryset.filter(retrieved_at__lte=end)
        return queryset


class AirQualityStationsView(ListAPIView):
    serializer_class = AirQualityStationSerializer

    def get_queryset(self):
        city = resolve_city(self.request)
        if city is None:
            return AirQualityStation.objects.none()
        return AirQualityStation.objects.filter(city=city, is_active=True).select_related("provider").order_by("name")


class AirQualityCurrentView(APIView):
    def get(self, request):
        city = resolve_city(request)
        if city is None:
            return Response(unavailable("air_quality", "No active city configured."))
        stations = AirQualityStation.objects.filter(city=city, is_active=True)
        if not stations.exists():
            return Response(unavailable("air_quality", "No air-quality stations configured for this city. Do not assume every location has a monitor."))
        latest = {}
        for observation in AirQualityObservation.objects.filter(station__in=stations).select_related("station", "provider").order_by("-measured_at")[:200]:
            latest.setdefault((observation.station_id, observation.parameter), observation)
        if not latest:
            return Response(unavailable("air_quality", "Stations exist but no measurements are stored yet."))
        items = []
        for observation in latest.values():
            meta = classify("air_quality", observation.data_source, observation.retrieved_at)
            items.append({"freshness": meta["freshness"], "stale": meta["stale"], "station": observation.station.name, "parameter": observation.parameter, "value": observation.value, "unit": observation.unit, "measured_at": observation.measured_at, "provider": observation.provider.name, "attribution": observation.provider.attribution})
        return Response({"freshness": "recent" if any(i["freshness"] == "recent" for i in items) else items[0]["freshness"], "kind": "air_quality", "data": items, "note": "AQI is shown only when supplied by the source; values are not computed by CityPulse."})


class AirQualityHistoryView(ListAPIView):
    serializer_class = AirQualityObservationSerializer

    def get_queryset(self):
        queryset = AirQualityObservation.objects.select_related("station", "provider").order_by("-measured_at")
        station = self.request.query_params.get("station")
        parameter = self.request.query_params.get("parameter")
        if station:
            queryset = queryset.filter(station_id=station)
        if parameter:
            queryset = queryset.filter(parameter=parameter)
        return queryset
