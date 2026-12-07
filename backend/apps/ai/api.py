"""AI chat API endpoints."""
import logging
import os

from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.cities.models import City
from apps.environment.models import AirQualityObservation, WeatherObservation
from apps.transport.models import TrafficObservation

from .models import AIProvider, ChatMessage, ChatSession
from .providers.groq import GroqProvider
from .providers.google import GoogleAIProvider
from .providers.ollama import OllamaProvider
from .providers.openrouter import OpenRouterProvider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are CityPulse's city assistant for residents and city staff. "
    "Answer using only the city data supplied below, plus general reasoning that does not invent facts. "
    "Rules: never invent numbers, statistics or addresses; if a value is unavailable, say so and why; "
    "always name the source and how fresh the data is; missing is not zero; "
    "never compute or estimate an AQI - only repeat it if the data provides it."
)


def _city_context(city) -> str:
    """Current stored city readings, with source and freshness for the model."""
    lines = [f"City: {city.name}, {city.country_name or ''} (timezone {city.timezone})."]
    weather = WeatherObservation.objects.filter(city=city).select_related("provider").order_by("-retrieved_at").first()
    if weather and weather.temperature_c is not None:
        provider = weather.provider.name if weather.provider else "unknown provider"
        lines.append(
            f"Weather [{weather.data_source}, {provider}, retrieved {weather.retrieved_at.isoformat()}]: "
            f"temperature {weather.temperature_c} C, humidity {weather.humidity_percent}%, wind {weather.wind_speed_kmh} km/h."
        )
    else:
        lines.append("Weather: unavailable - no stored reading.")
    readings = (
        AirQualityObservation.objects.filter(station__city=city)
        .exclude(value__isnull=True)
        .select_related("station")
        .order_by("-measured_at")[:12]
    )
    if readings:
        parts = [
            f"{reading.parameter} {reading.value} {reading.unit} at {reading.station.name} "
            f"(measured {reading.measured_at.isoformat()}, source {reading.data_source})"
            for reading in readings
        ]
        lines.append("Air quality (latest stored readings): " + "; ".join(parts) + ".")
    else:
        lines.append("Air quality: unavailable - no stored readings.")
    traffic = TrafficObservation.objects.filter(city=city).order_by("-observed_at").first()
    if traffic:
        lines.append(
            f"Traffic [{traffic.data_source}, observed {traffic.observed_at.isoformat()}]: "
            f"{traffic.congestion_level} on {traffic.road_name or 'city roads'}, speed {traffic.speed_kmh} km/h."
        )
    else:
        lines.append("Traffic: unavailable - no verified live source.")
    return "\n".join(lines)

PROVIDERS = {
    "google": GoogleAIProvider,
    "openrouter": OpenRouterProvider,
    "groq": GroqProvider,
    "ollama": OllamaProvider,
}


def _get_provider(name: str):
    if name not in PROVIDERS:
        raise ValueError(f"Unknown provider: {name}")
    return PROVIDERS[name]()


class ProvidersView(APIView):
    """List available AI providers and whether they are configured."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        configured = {
            "google": bool(os.environ.get("GOOGLE_AI_STUDIO_API_KEY")),
            "openrouter": bool(os.environ.get("OPENROUTER_API_KEY")),
            "groq": bool(os.environ.get("GROQ_API_KEY")),
            "ollama": True,  # local, no key needed
        }
        rows = {row.name: row for row in AIProvider.objects.all()}
        data = []
        for name in PROVIDERS:
            row = rows.get(name)
            if row is not None and not row.is_active:
                continue
            data.append(
                {
                    "name": name,
                    "display_name": row.display_name if row else name.title(),
                    "configured": configured.get(name, False),
                    "requires_key": row.requires_key if row else name != "ollama",
                }
            )
        return Response({"providers": data})


class ChatView(APIView):
    """Send a message and get an AI response."""
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai"

    def post(self, request):
        provider_name = request.data.get("provider", "ollama")
        message = request.data.get("message", "").strip()
        session_id = request.data.get("session_id")

        if not message:
            return Response(
                {"error": {"code": "empty_message", "message": "Message is required."}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(message) > 4000:
            return Response(
                {"error": {"code": "message_too_long", "message": "Messages are limited to 4000 characters."}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            provider = _get_provider(provider_name)
        except ValueError as exc:
            return Response(
                {"error": {"code": "unknown_provider", "message": str(exc)}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get or create session
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id, user=request.user)
            except ChatSession.DoesNotExist:
                return Response(
                    {"error": {"code": "not_found", "message": "Session not found."}},
                    status=status.HTTP_404_NOT_FOUND,
                )
        else:
            provider_obj, _ = AIProvider.objects.get_or_create(
                name=provider_name,
                defaults={"display_name": provider_name.title(), "is_active": True},
            )
            session = ChatSession.objects.create(
                user=request.user,
                title=message[:50],
                provider=provider_obj,
            )

        # Save user message
        ChatMessage.objects.create(session=session, role="user", content=message)

        # Build message history, grounded in the city's stored data. Only the
        # most recent messages are sent so long chats cannot grow without bound.
        city = request.user.city or City.objects.filter(is_active=True).order_by("id").first()
        system = SYSTEM_PROMPT
        if city is not None:
            system = f"{SYSTEM_PROMPT}\n\nCurrent city data:\n{_city_context(city)}"
        recent = list(session.messages.all().order_by("-created_at")[:20])[::-1]
        history = [{"role": "system", "content": system}] + [
            {"role": m.role, "content": m.content} for m in recent
        ]

        # Call provider
        try:
            reply = provider.chat(history)
        except Exception as exc:  # provider failure → honest error
            logger.exception("AI provider %s failed", provider_name)
            return Response(
                {
                    "error": {
                        "code": "provider_failure",
                        "message": f"AI provider '{provider_name}' is unavailable: {str(exc)[:200]}",
                    },
                    "session_id": session.id,
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Save assistant message
        ChatMessage.objects.create(session=session, role="assistant", content=reply)
        session.updated_at = timezone.now()
        session.save(update_fields=["updated_at"])

        return Response(
            {
                "session_id": session.id,
                "provider": provider_name,
                "reply": reply,
                "created_at": timezone.now().isoformat(),
            }
        )


class SessionsView(APIView):
    """List current user's chat sessions."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        sessions = ChatSession.objects.filter(user=request.user).order_by("-updated_at")
        data = [
            {
                "id": s.id,
                "title": s.title,
                "provider": s.provider.name if s.provider else None,
                "updated_at": s.updated_at.isoformat(),
            }
            for s in sessions
        ]
        return Response({"sessions": data})
