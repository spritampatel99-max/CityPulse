from rest_framework.views import exception_handler as drf_exception_handler


def standard_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return None
    detail = response.data
    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
        details = {}
    elif isinstance(detail, dict):
        message = "Validation failed."
        details = detail
    elif isinstance(detail, list):
        message = "; ".join(str(x) for x in detail)
        details = {"errors": detail}
    else:
        message = str(detail)
        details = {}
    request = context.get("request")
    response.data = {"error": {"code": getattr(exc, "default_code", "error"), "message": message, "details": details, "request_id": getattr(request, "request_id", None) if request else None}}
    return response
