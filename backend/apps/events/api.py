from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from apps.core.permissions import ADMIN_ROLES

from .models import Announcement, CityEvent


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = CityEvent
        fields = ["id", "uuid", "city", "title", "description", "category", "start_at", "end_at", "address", "latitude", "longitude", "organizer", "source", "status"]

    def validate(self, attrs):
        start = attrs.get("start_at", getattr(self.instance, "start_at", None))
        end = attrs.get("end_at", getattr(self.instance, "end_at", None))
        if start and end and end < start:
            raise serializers.ValidationError("end_at must be after start_at.")
        return attrs


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ["id", "uuid", "city", "department", "title", "body", "severity", "published_at", "expires_at", "audience"]


class EventViewSet(viewsets.ModelViewSet):
    queryset = CityEvent.objects.select_related("city").order_by("start_at")
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["city", "category", "status"]
    search_fields = ["title", "description"]

    def perform_create(self, serializer):
        if not (self.request.user.is_superuser or self.request.user.role in ADMIN_ROLES):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Only administrators can create events.")
        serializer.save(created_by=self.request.user)


class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.select_related("city").order_by("-published_at")
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["city", "severity", "audience"]

    def perform_create(self, serializer):
        if not (self.request.user.is_superuser or self.request.user.role in ADMIN_ROLES):
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Only administrators can publish announcements.")
        serializer.save(created_by=self.request.user)
