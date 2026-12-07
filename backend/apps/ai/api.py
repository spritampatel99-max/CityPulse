"""AI chat API endpoints."""
import logging
import os

from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AIProvider, ChatMessage, ChatSession
from .providers.groq import GroqProvider
from .providers.google import GoogleAIProvider
from .providers.ollama import OllamaProvider
from .providers.openrouter import OpenRouterProvider

logger = logging.getLogger(__name__)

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

    def post(self, request):
        provider_name = request.data.get("provider", "ollama")
        message = request.data.get("message", "").strip()
        session_id = request.data.get("session_id")

        if not message:
            return Response(
                {"error": {"code": "empty_message", "message": "Message is required."}},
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

        # Build message history
        history = [
            {"role": m.role, "content": m.content}
            for m in session.messages.all().order_by("created_at")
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
