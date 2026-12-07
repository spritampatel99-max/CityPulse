from rest_framework import serializers, viewsets

from apps.core.permissions import IsAdminRole

from .models import SystemSetting


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value", "value_type", "description", "is_secret_ref", "updated_at"]
        read_only_fields = ["updated_at"]

    def validate(self, attrs):
        if attrs.get("is_secret_ref") and attrs.get("value"):
            raise serializers.ValidationError("Secret settings must store a reference, never the secret value.")
        return attrs


class SystemSettingViewSet(viewsets.ModelViewSet):
    queryset = SystemSetting.objects.order_by("key")
    serializer_class = SystemSettingSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ["is_secret_ref"]
