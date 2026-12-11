from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from apps.accounts.api import AdminUserViewSet, CsrfView, LoginView, LogoutView, MeView, PasswordResetConfirmView, PasswordResetView, RegisterView
from apps.analytics.api import AdminAnalyticsView, AdminDashboardView, AnalyticsExportView, AnalyticsSummaryView
from apps.audit.api import AuditLogViewSet
from apps.cities.api import CityViewSet, DepartmentViewSet, LocationViewSet, PublicFacilityViewSet
from apps.complaints.api import ComplaintCategoryAdminViewSet, ComplaintCategoryViewSet, ComplaintViewSet
from apps.core.api import SystemSettingViewSet
from apps.core.views import HealthView, LiveView, ReadyView
from apps.core.config_status import ConfigStatusView
from apps.emergency.api import EmergencyServiceViewSet
from apps.environment.api import AirQualityCurrentView, AirQualityHistoryView, AirQualityStationsView, WeatherCurrentView, WeatherForecastView, WeatherHistoryView
from apps.events.api import AnnouncementViewSet, EventViewSet
from apps.notifications.api import NotificationViewSet
from apps.providers.api import ApiProviderViewSet, ApiRequestLogViewSet, ApiSyncJobViewSet
from apps.transport.api import AlertViewSet, RouteViewSet, ScheduleView, StopViewSet, TrafficCurrentView, TrafficHistoryView, VehiclePositionsView

router = DefaultRouter()
router.register("cities", CityViewSet)
router.register("locations", LocationViewSet)
router.register("departments", DepartmentViewSet)
router.register("facilities", PublicFacilityViewSet)
router.register("complaints", ComplaintViewSet, basename="complaint")
router.register("complaint-categories", ComplaintCategoryViewSet)
router.register("events", EventViewSet)
router.register("announcements", AnnouncementViewSet)
router.register("notifications", NotificationViewSet, basename="notification")
router.register("emergency-services", EmergencyServiceViewSet)
router.register("transport/routes", RouteViewSet)
router.register("transport/stops", StopViewSet)
router.register("transport/alerts", AlertViewSet)
router.register("traffic/history", TrafficHistoryView)
router.register("admin/users", AdminUserViewSet)
router.register("admin/providers", ApiProviderViewSet)
router.register("admin/sync-jobs", ApiSyncJobViewSet)
router.register("admin/request-logs", ApiRequestLogViewSet)
router.register("admin/audit-logs", AuditLogViewSet)
router.register("admin/complaint-categories", ComplaintCategoryAdminViewSet, basename="admin-complaint-categories")
router.register("admin/settings", SystemSettingViewSet)

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("api/v1/auth/register/", RegisterView.as_view()),
    path("api/v1/auth/login/", LoginView.as_view()),
    path("api/v1/auth/logout/", LogoutView.as_view()),
    path("api/v1/auth/csrf/", CsrfView.as_view()),
    path("api/v1/auth/password-reset/", PasswordResetView.as_view()),
    path("api/v1/auth/password-reset/confirm/", PasswordResetConfirmView.as_view()),
    path("api/v1/users/me/", MeView.as_view()),
    path("api/v1/weather/current/", WeatherCurrentView.as_view()),
    path("api/v1/weather/forecast/", WeatherForecastView.as_view()),
    path("api/v1/weather/history/", WeatherHistoryView.as_view()),
    path("api/v1/air-quality/current/", AirQualityCurrentView.as_view()),
    path("api/v1/air-quality/stations/", AirQualityStationsView.as_view()),
    path("api/v1/air-quality/history/", AirQualityHistoryView.as_view()),
    path("api/v1/transport/schedule/", ScheduleView.as_view()),
    path("api/v1/transport/vehicle-positions/", VehiclePositionsView.as_view()),
    path("api/v1/traffic/current/", TrafficCurrentView.as_view()),
    path("api/v1/analytics/summary/", AnalyticsSummaryView.as_view()),
    path("api/v1/admin/dashboard/", AdminDashboardView.as_view()),
    path("api/v1/admin/analytics/", AdminAnalyticsView.as_view()),
    path("api/v1/admin/analytics/export/", AnalyticsExportView.as_view()),
    path("api/v1/health/", HealthView.as_view()),
    path("health/", HealthView.as_view()),
    path("api/v1/config/status/", ConfigStatusView.as_view()),
    path("api/v1/live/", LiveView.as_view()),
    path("api/v1/ready/", ReadyView.as_view()),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
    path("api/v1/", include("django_prometheus.urls")),
    path("api/v1/ai/", include("apps.ai.api_urls")),
    path("api/v1/", include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
