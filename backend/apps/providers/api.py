from rest_framework import serializers, viewsets

from apps.core.permissions import IsAdminRole

from .models import ApiProvider, ApiRequestLog, ApiSyncJob


class ProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiProvider
        fields = ["id", "name", "slug", "category", "base_url", "auth_type", "secret_ref", "license", "attribution", "rate_limit_notes", "cache_ttl_seconds", "is_active"]


class SyncJobSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source="provider.name", read_only=True)

    class Meta:
        model = ApiSyncJob
        fields = ["id", "provider_name", "job_name", "schedule", "last_run_at", "last_success_at", "last_status", "last_error", "records_processed", "next_run_at"]


class RequestLogSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source="provider.name", read_only=True, default=None)

    class Meta:
        model = ApiRequestLog
        fields = ["id", "provider_name", "method", "url_redacted", "status_code", "latency_ms", "error_code", "error_message", "request_at"]


class ApiProviderViewSet(viewsets.ModelViewSet):
    queryset = ApiProvider.objects.order_by("name")
    serializer_class = ProviderSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ["category", "is_active"]
    search_fields = ["name", "slug"]


class ApiSyncJobViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ApiSyncJob.objects.select_related("provider").order_by("provider", "job_name")
    serializer_class = SyncJobSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ["provider", "last_status"]


class ApiRequestLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ApiRequestLog.objects.select_related("provider").order_by("-request_at")
    serializer_class = RequestLogSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ["provider", "status_code"]
