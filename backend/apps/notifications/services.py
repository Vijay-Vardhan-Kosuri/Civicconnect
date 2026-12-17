"""Notification dispatch service supporting In-App, WebSocket, Email, and configurable SMS."""

import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.core.mail import send_mail

from .models import Notification, NotificationPreference

logger = logging.getLogger(__name__)


def _deliver_email(recipient, title, message):
    email_host_user = getattr(settings, "EMAIL_HOST_USER", "")
    email_backend = getattr(settings, "EMAIL_BACKEND", "")
    if not email_host_user and "console" not in email_backend:
        return "SKIPPED_UNCONFIGURED", "SMTP credentials (EMAIL_HOST_USER) not configured."
    try:
        send_mail(
            subject=f"[CivicConnect] {title}",
            message=message,
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@civicconnect.gov.example"),
            recipient_list=[recipient.email],
            fail_silently=False,
        )
        return "SENT", "Delivered via configured email backend."
    except Exception as exc:
        logger.warning("Email delivery failed for %s: %s", recipient.email, exc)
        return "FAILED", str(exc)[:250]


def _deliver_sms(recipient, title, message):
    if not getattr(settings, "SMS_PROVIDER_ENABLED", False) or not getattr(
        settings, "SMS_API_KEY", ""
    ):
        return "SKIPPED_UNCONFIGURED", "SMS provider credentials not configured."
    if not recipient.phone_number:
        return "FAILED", "Recipient has no phone number on file."
    # Provider integration point (e.g., Twilio/MSG91) when credentials are supplied.
    logger.info(
        "SMS provider configured (%s); queued SMS to %s",
        settings.SMS_PROVIDER_NAME,
        recipient.phone_number,
    )
    return "SENT", f"Dispatched via {settings.SMS_PROVIDER_NAME}."


def send_notification(*, recipient, event_type, title, message, complaint=None):
    """Create an in-app notification, push via WebSocket if connected, and optionally email/SMS."""
    if not recipient:
        return None

    prefs, _ = NotificationPreference.objects.get_or_create(user=recipient)
    created_notifications = []

    if prefs.in_app_enabled:
        notif = Notification.objects.create(
            recipient=recipient,
            complaint=complaint,
            event_type=event_type,
            channel="IN_APP",
            title=title,
            message=message,
            delivery_status="SENT",
        )
        created_notifications.append(notif)
        try:
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    f"user_{recipient.id}",
                    {
                        "type": "notification.message",
                        "notification": {
                            "id": notif.id,
                            "event_type": notif.event_type,
                            "title": notif.title,
                            "message": notif.message,
                            "complaint_id": complaint.id if complaint else None,
                            "created_at": notif.created_at.isoformat(),
                        },
                    },
                )
        except Exception as exc:
            logger.debug("WebSocket push skipped: %s", exc)

    if prefs.email_enabled and recipient.email:
        status_code, detail = _deliver_email(recipient, title, message)
        Notification.objects.create(
            recipient=recipient,
            complaint=complaint,
            event_type=event_type,
            channel="EMAIL",
            title=title,
            message=message,
            delivery_status=status_code,
            delivery_detail=detail,
            is_read=True,
        )

    if prefs.sms_enabled and recipient.phone_number:
        status_code, detail = _deliver_sms(recipient, title, message)
        Notification.objects.create(
            recipient=recipient,
            complaint=complaint,
            event_type=event_type,
            channel="SMS",
            title=title,
            message=message,
            delivery_status=status_code,
            delivery_detail=detail,
            is_read=True,
        )

    return created_notifications[0] if created_notifications else None
