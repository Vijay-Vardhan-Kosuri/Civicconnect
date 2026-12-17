"""SLA calculation and escalation processing services."""

from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import RoleCode, User
from apps.audit.services import record_audit_log
from apps.complaints.models import (
    Complaint,
    ComplaintPriority,
    ComplaintStatus,
    ComplaintStatusHistory,
)
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification

from .models import EscalationEvent, EscalationRule, SLAPolicy

DEFAULT_SLA_HOURS = {
    ComplaintPriority.CRITICAL: 24,
    ComplaintPriority.HIGH: 48,
    ComplaintPriority.MEDIUM: 120,
    ComplaintPriority.LOW: 168,
}


def add_working_hours(start_dt, hours_to_add):
    """Add business/working hours (Mon-Fri, 09:00-17:00 UTC) to a datetime."""
    current = start_dt
    remaining_minutes = int(hours_to_add * 60)
    while remaining_minutes > 0:
        if current.weekday() < 5 and 9 <= current.hour < 17:
            minutes_left_today = (17 - current.hour) * 60 - current.minute
            step = min(remaining_minutes, minutes_left_today)
            current += timedelta(minutes=step)
            remaining_minutes -= step
        else:
            if current.hour >= 17 or current.weekday() >= 5:
                next_day = (current + timedelta(days=1)).replace(
                    hour=9, minute=0, second=0, microsecond=0
                )
                while next_day.weekday() >= 5:
                    next_day += timedelta(days=1)
                current = next_day
            elif current.hour < 9:
                current = current.replace(hour=9, minute=0, second=0, microsecond=0)
    return current


def get_applicable_sla_policy(category, priority):
    """Find category-specific SLA policy or fall back to global priority policy."""
    if category:
        policy = SLAPolicy.objects.filter(
            category=category, priority=priority, is_active=True
        ).first()
        if policy:
            return policy
    return SLAPolicy.objects.filter(
        category__isnull=True, priority=priority, is_active=True
    ).first()


def calculate_expected_resolution(complaint):
    """Compute expected_resolution_at based on configurable SLA policy."""
    start = complaint.sla_start_at or timezone.now()
    policy = get_applicable_sla_policy(complaint.category, complaint.priority)
    if policy:
        if policy.target_type == "WORKING_HOURS":
            return add_working_hours(start, policy.target_hours)
        return start + timedelta(hours=policy.target_hours)
    fallback_hours = DEFAULT_SLA_HOURS.get(complaint.priority, 120)
    return start + timedelta(hours=fallback_hours)


def escalate_complaint(
    complaint, *, rule=None, triggered_by=None, reason="SLA threshold breached", is_automatic=True
):
    """Escalate a complaint, record history & audit log, and notify admins."""
    with transaction.atomic():
        next_level = (complaint.escalation_level or 0) + 1
        prev_status = complaint.status
        complaint.escalation_level = next_level
        complaint.is_overdue = True
        if complaint.can_transition_to(ComplaintStatus.ESCALATED):
            complaint.status = ComplaintStatus.ESCALATED
            ComplaintStatusHistory.objects.create(
                complaint=complaint,
                from_status=prev_status,
                to_status=ComplaintStatus.ESCALATED,
                changed_by=triggered_by,
                notes=f"Escalated (Level {next_level}): {reason}",
                is_visible_to_citizen=True,
            )
        complaint.save(update_fields=["escalation_level", "is_overdue", "status", "updated_at"])

        event = EscalationEvent.objects.create(
            complaint=complaint,
            rule=rule,
            escalation_level=next_level,
            triggered_by=triggered_by,
            is_automatic=is_automatic,
            reason=reason,
        )

    record_audit_log(
        action="ESCALATION_TRIGGERED",
        entity_type="Complaint",
        entity_id=complaint.id,
        user=triggered_by,
        description=f"Complaint {complaint.reference_number} escalated to level {next_level}",
        metadata={"level": next_level, "is_automatic": is_automatic, "reason": reason},
    )

    recipients = set()
    if complaint.department and complaint.department.head_admin:
        recipients.add(complaint.department.head_admin)
    municipal_admins = User.objects.filter(
        role__code=RoleCode.MUNICIPAL_ADMIN,
        municipality=complaint.municipality,
        is_active=True,
    )
    for admin_user in municipal_admins:
        recipients.add(admin_user)

    for recipient in recipients:
        send_notification(
            recipient=recipient,
            complaint=complaint,
            event_type=NotificationEventType.COMPLAINT_ESCALATED,
            title=f"Escalation L{next_level}: {complaint.reference_number}",
            message=f"Complaint '{complaint.title}' breached SLA and was escalated. Reason: {reason}",
        )

    return event


def process_overdue_complaints():
    """Detect overdue open complaints and trigger automatic escalation."""
    now = timezone.now()
    terminal_statuses = [
        ComplaintStatus.RESOLVED,
        ComplaintStatus.CLOSED,
        ComplaintStatus.REJECTED,
    ]
    overdue_qs = Complaint.objects.filter(expected_resolution_at__lt=now).exclude(
        status__in=terminal_statuses
    )

    escalated_count = 0
    rules = list(EscalationRule.objects.filter(is_active=True).order_by("level"))

    for complaint in overdue_qs:
        overdue_hours = (now - complaint.expected_resolution_at).total_seconds() / 3600
        if not complaint.is_overdue:
            complaint.is_overdue = True
            complaint.save(update_fields=["is_overdue", "updated_at"])

        target_level = complaint.escalation_level + 1
        matching_rule = next(
            (
                r
                for r in rules
                if r.level == target_level and overdue_hours >= r.overdue_hours_threshold
            ),
            None,
        )
        if matching_rule or complaint.escalation_level == 0:
            escalate_complaint(
                complaint,
                rule=matching_rule,
                reason=f"Overdue by {overdue_hours:.1f} hours past SLA deadline.",
                is_automatic=True,
            )
            escalated_count += 1

    return escalated_count
