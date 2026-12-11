"""
Safe runtime configuration status endpoint.

Returns ONLY booleans / names / non-secret metadata so the UI can show what is
configured. NEVER returns secret values.
"""
import os

from django.conf import settings
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


def _has(name: str) -> bool:
    val = os.environ.get(name)
    return bool(val and val.strip() and val.strip() not in {"change-me", "change-me-to-a-long-random-string"})


class ConfigStatusView(APIView):
    """Public-safe configuration status (no secrets)."""

    permission_classes = [AllowAny]
    authentication_classes = []  # no session/CSRF needed for a read-only probe

    def get(self, request):
        db_engine = os.environ.get("DB_ENGINE", "mysql").lower()
        providers = {
            "google": _has("GOOGLE_AI_STUDIO_API_KEY"),
            "openrouter": _has("OPENROUTER_API_KEY"),
            "groq": _has("GROQ_API_KEY"),
            "ollama": True,  # local, no key
        }
        data_sources = {
            "open_meteo_weather": True,  # no key required
            "open_meteo_air_quality": True,  # no key required
            "openaq": _has("OPENAQ_API_KEY"),
            "data_gov_in": _has("DATA_GOV_IN_API_KEY"),
            "overpass_osm": True,
            "nominatim_geocoding": True,
        }
        db_password = os.environ.get("DB_PASSWORD")
        db_configured = db_engine == "sqlite" or bool(db_password and db_password.strip() not in {"change-me", ""})
        return Response(
            {
                "status": "ok",
                "debug": bool(settings.DEBUG),
                "database": {"engine": db_engine, "configured": db_configured},
                "secret_key_configured": _has("DJANGO_SECRET_KEY"),
                "ai_providers": providers,
                "data_sources": data_sources,
                "maps": {
                    "tile_url_configured": bool(os.environ.get("NEXT_PUBLIC_MAP_TILE_URL")),
                },
                "config_file": "config/api-keys.env (copy to config/api-keys.local.env for real secrets)",
                "notes": [
                    "This endpoint never returns secret values, only configured/unconfigured status.",
                    "Paste API keys into config/api-keys.env (or config/api-keys.local.env) and restart the backend.",
                ],
            }
        )
