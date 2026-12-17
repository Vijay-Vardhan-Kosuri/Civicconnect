"""Helper service for recording audit logs consistently."""

import logging

from .middleware import get_audit_context, get_client_ip
from .models import AuditLog

logger = logging.getLogger(__name__)


def record_audit_log(
    *,
    action,
    entity_type,
    entity_id="",
    user=None,
    description="",
    metadata=None,
    request=None,
):
    """Create an immutable AuditLog entry."""
    ctx = get_audit_context()
    ip_address = get_client_ip(request) if request is not None else ctx.get("ip_address")
    user_agent = (
        (request.META.get("HTTP_USER_AGENT") or "")[:512]
        if request is not None
        else ctx.get("user_agent", "")
    )
    try:
        return AuditLog.objects.create(
            user=user if (user and getattr(user, "is_authenticated", True)) else None,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id is not None else "",
            description=description,
            metadata=metadata or {},
            ip_address=ip_address,
            user_agent=user_agent,
        )
    except Exception as exc:
        logger.exception("Failed to record audit log: %s", exc)
        return None
