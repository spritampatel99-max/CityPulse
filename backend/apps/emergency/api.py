from rest_framework import serializers, viewsets

from .models import EmergencyService


class EmergencyServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyService
        fields = ["id", "uuid", "city", "name", "service_type", "phone", "phone_verified", "hours", "address", "latitude", "longitude", "source", "verified_at"]


class EmergencyServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EmergencyService.objects.select_related("city").order_by("service_type", "name")
    serializer_class = EmergencyServiceSerializer
    filterset_fields = ["city", "service_type", "phone_verified"]
    search_fields = ["name", "address"]
