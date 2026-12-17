"""Standardized DRF exception handler."""

import logging

from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """Return consistent JSON error payloads without leaking internals."""
    response = exception_handler(exc, context)
    if response is not None:
        view = context.get("view")
        logger.warning(
            "API error %s in %s: %s",
            response.status_code,
            view.__class__.__name__ if view else "unknown",
            response.data,
        )
        payload = {
            "success": False,
            "status_code": response.status_code,
            "errors": response.data,
        }
        if isinstance(response.data, dict) and "detail" in response.data:
            payload["message"] = str(response.data["detail"])
        else:
            payload["message"] = "Request validation or permission error."
        response.data = payload
    return response
