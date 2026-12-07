from rest_framework import serializers

from .models import AirQualityObservation, AirQualityStation, WeatherObservation


class WeatherObservationSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source="provider.name", read_only=True)
    data_source = serializers.CharField(read_only=True)

    class Meta:
        model = WeatherObservation
        fields = ["id", "temperature_c", "humidity_percent", "wind_speed_kmh", "wind_direction_deg", "precipitation_mm", "weather_code", "cloud_cover_percent", "pressure_hpa", "units", "measured_at", "retrieved_at", "data_source", "provider_name"]


class AirQualityStationSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source="provider.name", read_only=True)
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()

    class Meta:
        model = AirQualityStation
        fields = ["id", "name", "external_id", "station_type", "source", "verified_at", "provider_name", "latitude", "longitude"]

    def get_latitude(self, obj):
        return obj.location.latitude if obj.location else None

    def get_longitude(self, obj):
        return obj.location.longitude if obj.location else None


class AirQualityObservationSerializer(serializers.ModelSerializer):
    station_name = serializers.CharField(source="station.name", read_only=True)
    provider_name = serializers.CharField(source="provider.name", read_only=True)

    class Meta:
        model = AirQualityObservation
        fields = ["id", "station_name", "parameter", "value", "unit", "measured_at", "retrieved_at", "quality_flag", "data_source", "provider_name"]
