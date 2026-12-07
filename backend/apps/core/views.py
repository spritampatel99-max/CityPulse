from django.db import connection
from django.http import JsonResponse
from django.views import View


class HealthView(View):
    def get(self, request):
        return JsonResponse({"status": "ok", "service": "citypulse-api"})


class LiveView(View):
    def get(self, request):
        return JsonResponse({"status": "alive"})


class ReadyView(View):
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            return JsonResponse({"status": "not_ready", "database": "unavailable"}, status=503)
        return JsonResponse({"status": "ready", "database": "ok"})
