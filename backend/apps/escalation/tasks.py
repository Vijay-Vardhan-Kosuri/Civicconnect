"""Celery tasks for SLA monitoring and automatic escalation."""

from celery import shared_task
from django.utils import timezone

from apps.complaints.models import Complaint, ComplaintStatus
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification

from .services import process_overdue_complaints


@shared_task
def check_and_escalate_overdue_complaints():
    count = process_overdue_complaints()
    return {"escalated_complaints": count}


@shared_task
def send_sla_approaching_warnings():
    """Notify department admins when open complaints are within 6 hours of SLA breach."""
    now = timezone.now()
    soon = now + timezone.timedelta(hours=6)
    at_risk = (
        Complaint.objects.filter(
            expected_resolution_at__gt=now,
            expected_resolution_at__lte=soon,
            is_overdue=False,
        )
        .exclude(
            status__in=[
                ComplaintStatus.RESOLVED,
                ComplaintStatus.CLOSED,
                ComplaintStatus.REJECTED,
            ]
        )
        .select_related("department__head_admin")
    )

    notified = 0
    for complaint in at_risk:
        if complaint.department and complaint.department.head_admin:
            send_notification(
                recipient=complaint.department.head_admin,
                complaint=complaint,
                event_type=NotificationEventType.STATUS_UPDATED,
                title=f"SLA Warning: {complaint.reference_number}",
                message=f"Complaint '{complaint.title}' is approaching its SLA resolution deadline.",
            )
            notified += 1
    return {"warnings_sent": notified}
