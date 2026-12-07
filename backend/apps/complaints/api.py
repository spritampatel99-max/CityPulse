import hashlib
import math
import os
import secrets
import uuid

from django.conf import settings
from django.http import FileResponse
from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from apps.cities.models import City
from apps.core.permissions import STAFF_ROLES, IsOwnerOrStaff

from .models import Complaint, ComplaintAttachment, ComplaintCategory, ComplaintComment, ComplaintStatusHistory

ALLOWED_TRANSITIONS = {"submitted": {"under_review", "rejected", "closed"}, "under_review": {"assigned", "rejected", "closed"}, "assigned": {"in_progress", "rejected", "closed"}, "in_progress": {"resolved", "rejected", "closed"}, "resolved": {"closed"}, "rejected": {"closed"}, "closed": set()}
ALLOWED_MIME = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def is_staff(user):
    return bool(user and user.is_authenticated and (user.is_superuser or user.role in STAFF_ROLES))


def haversine_km(lat1, lon1, lat2, lon2):
    radius = 6371.0
    dlat = math.radians(float(lat2) - float(lat1))
    dlon = math.radians(float(lon2) - float(lon1))
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(float(lat1))) * math.cos(math.radians(float(lat2))) * math.sin(dlon / 2) ** 2
    return radius * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def new_tracking_number():
    while True:
        candidate = f"CP-{timezone.now():%Y%m%d}-{secrets.token_hex(3).upper()}"
        if not Complaint.objects.filter(tracking_number=candidate).exists():
            return candidate


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintCategory
        fields = ["id", "name", "slug", "department_hint", "is_active"]


class HistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source="changed_by.username", read_only=True)

    class Meta:
        model = ComplaintStatusHistory
        fields = ["id", "from_status", "to_status", "changed_by_name", "note", "created_at"]


class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = ComplaintComment
        fields = ["id", "author_name", "body", "is_internal", "created_at"]


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplaintAttachment
        fields = ["id", "original_filename", "mime_type", "size_bytes", "checksum", "scan_status", "created_at"]


class ComplaintListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = Complaint
        fields = ["id", "uuid", "tracking_number", "city", "category_name", "title", "status", "priority", "department_name", "latitude", "longitude", "created_at", "updated_at"]


class ComplaintDetailSerializer(ComplaintListSerializer):
    citizen_name = serializers.CharField(source="citizen.username", read_only=True)
    assigned_staff_name = serializers.CharField(source="assigned_staff.username", read_only=True, default=None)

    class Meta(ComplaintListSerializer.Meta):
        fields = ComplaintListSerializer.Meta.fields + ["description", "address", "citizen_name", "assigned_staff_name", "duplicate_of", "resolved_at", "closed_at"]


class ComplaintWriteSerializer(serializers.ModelSerializer):
    city = serializers.PrimaryKeyRelatedField(queryset=City.objects.filter(is_active=True), required=False)

    class Meta:
        model = Complaint
        fields = ["category", "title", "description", "address", "location", "latitude", "longitude", "city"]

    def validate_category(self, value):
        if not value.is_active:
            raise serializers.ValidationError("Category is not active.")
        return value

    def validate_city(self, value):
        if not value.is_active:
            raise serializers.ValidationError("City is not active.")
        return value

    def validate(self, attrs):
        lat, lon = attrs.get("latitude"), attrs.get("longitude")
        if (lat is None) != (lon is None):
            raise serializers.ValidationError("Provide both latitude and longitude, or neither.")
        if lat is not None and not (-90 <= float(lat) <= 90):
            raise serializers.ValidationError({"latitude": "Latitude must be between -90 and 90."})
        if lon is not None and not (-180 <= float(lon) <= 180):
            raise serializers.ValidationError({"longitude": "Longitude must be between -180 and 180."})
        return attrs


class ComplaintUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = ["title", "description", "address", "location", "latitude", "longitude", "status", "priority", "department", "assigned_staff"]

    def validate(self, attrs):
        user = self.context["request"].user
        complaint = self.instance
        new_status = attrs.get("status")
        if not is_staff(user):
            if complaint.status not in {"submitted", "under_review"}:
                raise ValidationError("This complaint can no longer be edited by its reporter.")
            if new_status or attrs.get("department") or attrs.get("assigned_staff") or attrs.get("priority"):
                raise PermissionDenied("Only authorised staff can change workflow fields.")
        if new_status and new_status != complaint.status:
            if new_status not in ALLOWED_TRANSITIONS.get(complaint.status, set()):
                raise ValidationError({"status": f"Invalid transition {complaint.status} -> {new_status}."})
        lat, lon = attrs.get("latitude", complaint.latitude), attrs.get("longitude", complaint.longitude)
        if lat is not None and not (-90 <= float(lat) <= 90):
            raise ValidationError({"latitude": "Latitude must be between -90 and 90."})
        if lon is not None and not (-180 <= float(lon) <= 180):
            raise ValidationError({"longitude": "Longitude must be between -180 and 180."})
        return attrs


def notify(user, title, body, data):
    from apps.notifications.models import Notification

    Notification.objects.create(user=user, type="complaint_status", title=title, body=body, data=data)


class ComplaintCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ComplaintCategory.objects.filter(is_active=True).order_by("name")
    serializer_class = CategorySerializer


class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = Complaint.objects.select_related("category", "city", "department", "citizen", "assigned_staff").order_by("-created_at")
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrStaff]
    http_method_names = ["get", "post", "patch", "head", "options"]
    filterset_fields = ["status", "category", "city", "department", "priority", "duplicate_of"]
    search_fields = ["title", "tracking_number"]
    ordering_fields = ["created_at", "updated_at", "priority"]

    def get_serializer_class(self):
        if self.action == "create":
            return ComplaintWriteSerializer
        if self.action in {"update", "partial_update"}:
            return ComplaintUpdateSerializer
        if self.action == "list":
            return ComplaintListSerializer
        return ComplaintDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list" and self.request.query_params.get("mine") == "true":
            if not self.request.user.is_authenticated:
                return queryset.none()
            queryset = queryset.filter(citizen=self.request.user)
        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        city = data.get("city") or (request.user.city if request.user.city_id else None) or City.objects.filter(is_active=True).order_by("id").first()
        if city is None:
            raise ValidationError({"city": "No active city configured."})
        duplicate = None
        if data.get("latitude") is not None and data.get("longitude") is not None:
            for candidate in Complaint.objects.filter(city=city, category=data["category"], status__in=["submitted", "under_review", "assigned", "in_progress"], latitude__isnull=False, longitude__isnull=False)[:100]:
                if haversine_km(data["latitude"], data["longitude"], candidate.latitude, candidate.longitude) <= 0.2:
                    duplicate = candidate
                    break
        complaint = Complaint.objects.create(tracking_number=new_tracking_number(), citizen=request.user, city=city, duplicate_of=duplicate, **{key: value for key, value in data.items() if key != "city"})
        ComplaintStatusHistory.objects.create(complaint=complaint, from_status="", to_status=complaint.status, changed_by=request.user, note="Complaint submitted.")
        response = ComplaintDetailSerializer(complaint).data
        if duplicate:
            response["duplicate_warning"] = f"A similar open complaint exists: {duplicate.tracking_number}."
        return Response(response, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        complaint = serializer.instance
        old_status, old_department, old_staff = complaint.status, complaint.department_id, complaint.assigned_staff_id
        updated = serializer.save()
        if updated.status != old_status:
            ComplaintStatusHistory.objects.create(complaint=updated, from_status=old_status, to_status=updated.status, changed_by=self.request.user, note=str(self.request.data.get("note", ""))[:512])
            if updated.status == "resolved":
                updated.resolved_at = timezone.now()
            if updated.status == "closed":
                updated.closed_at = timezone.now()
            updated.save(update_fields=["resolved_at", "closed_at"])
            notify(updated.citizen, f"Complaint {updated.tracking_number} is now {updated.get_status_display()}", "Your report status changed.", {"complaint_id": updated.id})
        if updated.department_id and (updated.department_id != old_department or updated.assigned_staff_id != old_staff):
            from .models import ComplaintAssignment

            ComplaintAssignment.objects.create(complaint=updated, department=updated.department, staff=updated.assigned_staff, assigned_by=self.request.user, assigned_at=timezone.now())

    @action(detail=True, methods=["get", "post"], parser_classes=[MultiPartParser, FormParser])
    def attachments(self, request, pk=None):
        complaint = self.get_object()
        if not (is_staff(request.user) or complaint.citizen_id == request.user.id):
            raise PermissionDenied("Only the reporter or staff can access attachments.")
        if request.method == "GET":
            return Response(AttachmentSerializer(complaint.attachments.all(), many=True).data)
        upload = request.FILES.get("file")
        if upload is None:
            raise ValidationError({"file": "No file provided."})
        if upload.content_type not in ALLOWED_MIME:
            raise ValidationError({"file": "Only JPEG, PNG or WebP images are accepted."})
        if upload.size > MAX_UPLOAD_BYTES:
            raise ValidationError({"file": "File exceeds 5 MB."})
        head = upload.read(16)
        upload.seek(0)
        is_jpeg = head.startswith(b"\xff\xd8\xff")
        is_png = head.startswith(b"\x89PNG\r\n\x1a\n")
        is_webp = head[:4] == b"RIFF" and head[8:12] == b"WEBP"
        if not ((upload.content_type == "image/jpeg" and is_jpeg) or (upload.content_type == "image/png" and is_png) or (upload.content_type == "image/webp" and is_webp)):
            raise ValidationError({"file": "File content does not match an accepted image type."})
        digest = hashlib.sha256()
        for chunk in upload.chunks():
            digest.update(chunk)
        upload.seek(0)
        stored = f"{uuid.uuid4().hex}.{ALLOWED_MIME[upload.content_type]}"
        relative = os.path.join("complaints", stored)
        absolute = os.path.join(settings.MEDIA_ROOT, relative)
        os.makedirs(os.path.dirname(absolute), exist_ok=True)
        with open(absolute, "wb") as handle:
            for chunk in upload.chunks():
                handle.write(chunk)
        attachment = ComplaintAttachment.objects.create(complaint=complaint, uploaded_by=request.user, storage_key=relative, original_filename=os.path.basename(upload.name)[:255], stored_filename=stored, mime_type=upload.content_type, size_bytes=upload.size, checksum=digest.hexdigest())
        return Response(AttachmentSerializer(attachment).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path=r"attachments/(?P<attachment_id>\d+)/download")
    def download_attachment(self, request, pk=None, attachment_id=None):
        complaint = self.get_object()
        if not (is_staff(request.user) or complaint.citizen_id == request.user.id):
            raise PermissionDenied("Only the reporter or staff can download attachments.")
        attachment = complaint.attachments.filter(pk=attachment_id).first()
        if attachment is None:
            raise ValidationError({"attachment": "Not found."})
        path = os.path.join(settings.MEDIA_ROOT, attachment.storage_key)
        if not os.path.isfile(path):
            raise ValidationError({"attachment": "File is no longer available."})
        return FileResponse(open(path, "rb"), as_attachment=True, filename=attachment.original_filename, content_type=attachment.mime_type)

    @action(detail=True, methods=["get", "post"])
    def comments(self, request, pk=None):
        complaint = self.get_object()
        if request.method == "GET":
            queryset = complaint.comments.filter(deleted_at__isnull=True)
            if not is_staff(request.user):
                queryset = queryset.filter(is_internal=False)
            return Response(CommentSerializer(queryset, many=True).data)
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required.")
        body = (request.data.get("body") or "").strip()
        if not body:
            raise ValidationError({"body": "Comment cannot be empty."})
        internal = bool(request.data.get("is_internal")) and is_staff(request.user)
        comment = ComplaintComment.objects.create(complaint=complaint, author=request.user, body=body[:5000], is_internal=internal)
        return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        complaint = self.get_object()
        if not (is_staff(request.user) or complaint.citizen_id == request.user.id):
            raise PermissionDenied("Only the reporter or staff can view the status history.")
        return Response(HistorySerializer(complaint.status_history.all(), many=True).data)


class ComplaintCategoryAdminViewSet(viewsets.ModelViewSet):
    queryset = ComplaintCategory.objects.order_by("name")
    serializer_class = CategorySerializer
    filterset_fields = ["is_active"]
    search_fields = ["name"]

    def get_permissions(self):
        from apps.core.permissions import IsAdminRole

        return [IsAdminRole()]
