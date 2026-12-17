"""Middleware to capture request IP and user agent in thread-local context for audit logging."""

import threading

_audit_context = threading.local()


def get_client_ip(request):
    """Extract client IP address from request headers safely."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def get_audit_context():
    return {
        "ip_address": getattr(_audit_context, "ip_address", None),
        "user_agent": getattr(_audit_context, "user_agent", ""),
    }


class AuditContextMiddleware:
    """Stores IP and User-Agent per request for audit trail helpers."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _audit_context.ip_address = get_client_ip(request)
        _audit_context.user_agent = (request.META.get("HTTP_USER_AGENT") or "")[:512]
        try:
            response = self.get_response(request)
        finally:
            _audit_context.ip_address = None
            _audit_context.user_agent = ""
        return response
