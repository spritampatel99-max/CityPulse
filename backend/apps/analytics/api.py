import csv

from django.db.models import Count
from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.cities.models import City
from apps.complaints.models import Complaint
from apps.core.permissions import IsStaffRole
from apps.core.utils import resolve_city
from apps.environment.models import AirQualityObservation, WeatherObservation
from apps.providers.models import ApiProvider, ApiSyncJob
from apps.transport.models import TrafficObservation, TransportRoute, TransportStop

from .native import NATIVE_AVAILABLE, summarize, trend


def coverage(queryset, field):
    count = queryset.count()
    if count == 0:
        return {"count": 0, "first": None, "last": None, "note": "No data. This is not zero - it is unavailable."}
    return {"count": count, "first": getattr(queryset.order_by(field).first(), field), "last": getattr(queryset.order_by("-" + field).first(), field)}


def city_summary(city):
    weather = WeatherObservation.objects.filter(city=city)
    air = AirQualityObservation.objects.filter(station__city=city)
    complaints = Complaint.objects.filter(city=city)
    total = complaints.count()
    resolved = complaints.filter(status="resolved").count()
    temperatures = [float(o.temperature_c) for o in weather.exclude(temperature_c__isnull=True)[:500]]
    pm25 = [float(o.value) for o in air.filter(parameter="pm25", value__isnull=False)[:500]]
    return {
        "city": city.slug,
        "environment": {"weather": coverage(weather, "retrieved_at"), "air_quality": coverage(air, "measured_at"), "temperature": summarize(temperatures), "temperature_trend": trend(temperatures), "pm25": summarize(pm25)},
        "complaints": {"total": total, "resolved": resolved, "resolution_rate": round(resolved / total, 3) if total else None, "by_status": {row["status"]: row["count"] for row in complaints.values("status").annotate(count=Count("id"))}, "note": "Counts only reflect reports recorded in CityPulse, not all city issues."},
        "transport": {"routes": TransportRoute.objects.filter(agency__city=city).count(), "stops": TransportStop.objects.filter(city=city).count()},
        "traffic": coverage(TrafficObservation.objects.filter(city=city), "observed_at"),
        "method": "native-cpp" if NATIVE_AVAILABLE else "python",
    }


class AnalyticsSummaryView(APIView):
    def get(self, request):
        city = resolve_city(request)
        if city is None:
            return Response({"data": None, "reason": "No active city configured."})
        return Response({"data": city_summary(city), "note": "Incomplete data is not complete statistical coverage."})


class AdminDashboardView(APIView):
    permission_classes = [IsStaffRole]

    def get(self, request):
        complaints = Complaint.objects.all()
        return Response({"users": User.objects.count(), "cities": City.objects.filter(is_active=True).count(), "complaints_by_status": {row["status"]: row["count"] for row in complaints.values("status").annotate(count=Count("id"))}, "providers_active": ApiProvider.objects.filter(is_active=True).count(), "sync_failures": ApiSyncJob.objects.filter(last_status="failed").count()})


class AdminAnalyticsView(APIView):
    permission_classes = [IsStaffRole]

    def get(self, request):
        return Response({"cities": [city_summary(city) for city in City.objects.filter(is_active=True)], "note": "Incomplete data is not complete statistical coverage."})


class AnalyticsExportView(APIView):
    permission_classes = [IsStaffRole]

    def get(self, request):
        city = resolve_city(request)
        queryset = Complaint.objects.filter(city=city) if city else Complaint.objects.all()
        start, end = request.query_params.get("start"), request.query_params.get("end")
        if start:
            queryset = queryset.filter(created_at__gte=start)
        if end:
            queryset = queryset.filter(created_at__lte=end)
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="citypulse-complaints.csv"'
        writer = csv.writer(response)
        writer.writerow(["tracking_number", "city", "category", "status", "Priority", "created_at", "resolved_at"])
        for complaint in queryset.select_related("city", "category").order_by("created_at")[:5000]:
            writer.writerow([complaint.tracking_number, complaint.city.slug, complaint.category.slug, complaint.status, complaint.priority, complaint.created_at.isoformat(), complaint.resolved_at.isoformat() if complaint.resolved_at else ""])
        return response
