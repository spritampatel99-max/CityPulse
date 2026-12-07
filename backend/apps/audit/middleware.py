import uuid


class RequestContextMiddleware:
    """Attaches a request id and records an audit entry for authenticated mutations.

    Never stores request bodies, credentials or tokens. Failures never break responses.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        if request.method in {"POST", "PUT", "PATCH", "DELETE"} and getattr(request, "user", None) and request.user.is_authenticated:
            try:
                from apps.audit.models import AuditLog

                parts = [part for part in request.path.split("/") if part]
                AuditLog.objects.create(actor=request.user, action=f"{request.method} {request.path}"[:100], resource_type=parts[-1][:50] if parts else "", ip=(request.META.get("REMOTE_ADDR") or "")[:45], user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:512], request_id=request.request_id)
            except Exception:
                pass
        return response
