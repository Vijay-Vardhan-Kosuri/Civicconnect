"""Celery background tasks for account maintenance."""

from celery import shared_task
from django.utils import timezone

from .models import UserSession


@shared_task
def cleanup_expired_sessions():
    """Marks expired user sessions as inactive."""
    expired = UserSession.objects.filter(is_active=True, expires_at__lt=timezone.now())
    count = expired.update(is_active=False, revoked_at=timezone.now())
    return {"deactivated_sessions": count}
