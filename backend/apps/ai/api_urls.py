"""AI chat URL routes."""
from django.urls import path

from .api import ChatView, ProvidersView, SessionsView

urlpatterns = [
    path("providers/", ProvidersView.as_view(), name="ai-providers"),
    path("sessions/", SessionsView.as_view(), name="ai-sessions"),
    path("chat/", ChatView.as_view(), name="ai-chat"),
]
