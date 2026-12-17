"""Domain services for complaint creation, status transitions, and SLA tracking."""
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.audit.services import record_audit_log
from apps.escalation.services import calculate_expected_resolution
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification
from .models import ComplaintStatus, ComplaintStatusHistory


def create_complaint_record(validated_data, citizen, request=None):
    """Create a complaint, set SLA deadline, record initial history & audit log."""
    with transaction.atomic():
        category = validated_data.get("category")
        if not validated_data.get("department") and category and category.default_department:
            validated_data["department"] = category.default_department

        complaint = validated_data["__instance__"] if "__instance__" in validated_data else None
        from .models import Complaint

        complaint = Complaint(citizen=citizen, **validated_data)
        complaint.sla_start_at = timezone.now()
        complaint.expected_resolution_at = calculate_expected_resolution(complaint)
        complaint.save()

        ComplaintStatusHistory.objects.create(
            complaint=complaint,
            from_status=None,
            to_status=ComplaintStatus.SUBMITTED,
            changed_by=citizen,
            notes="Grievance submitted by citizen.",
            is_visible_to_citizen=True,
        )

    record_audit_log(
        action="COMPLAINT_CREATED",
        entity_type="Complaint",
        entity_id=complaint.id,
        user=citizen,
        description=f"Submitted complaint {complaint.reference_number}",
        metadata={"category": complaint.category.name, "priority": complaint.priority},
        request=request,
    )

    send_notification(
        recipient=citizen,
        complaint=complaint,
        event_type=NotificationEventType.COMPLAINT_SUBMITTED,
        title=f"Complaint Registered: {complaint.reference_number}",
        message=f"Your grievance '{complaint.title}' has been submitted and assigned reference {complaint.reference_number}.",
    )
    if complaint.department and complaint.department.head_admin:
        send_notification(
            recipient=complaint.department.head_admin,
            complaint=complaint,
            event_type=NotificationEventType.COMPLAINT_SUBMITTED,
            title=f"New Grievance: {complaint.reference_number}",
            message=f"A new {complaint.priority} complaint '{complaint.title}' requires verification.",
        )

    return complaint


def transition_complaint_status(
    complaint,
    *,
    to_status,
    actor,
    notes="",
    is_visible_to_citizen=True,
    request=None,
):
    """Validate and execute a complaint status transition with full auditability."""
    if not complaint.can_transition_to(to_status):
        raise ValidationError(
            {
                "status": f"Invalid status transition from '{complaint.status}' to '{to_status}'."
            }
        )

    from_status = complaint.status
    with transaction.atomic():
        complaint.status = to_status
        now = timezone.now()
        update_fields = ["status", "updated_at"]

        if to_status == ComplaintStatus.VERIFIED:
            complaint.verified_by = actor
            complaint.verified_at = now
            if notes:
                complaint.verification_notes = notes
            update_fields.extend(["verified_by", "verified_at", "verification_notes"])
        elif to_status == ComplaintStatus.RESOLVED:
            complaint.resolved_at = now
            complaint.is_overdue = False
            update_fields.extend(["resolved_at", "is_overdue"])
        elif to_status == ComplaintStatus.CLOSED:
            complaint.closed_at = now
            update_fields.append("closed_at")
        elif to_status == ComplaintStatus.REJECTED:
            if notes:
                complaint.rejection_reason = notes
            update_fields.append("rejection_reason")
        elif to_status == ComplaintStatus.REOPENED:
            complaint.reopened_count += 1
            complaint.resolved_at = None
            complaint.closed_at = None
            update_fields.extend(["reopened_count", "resolved_at", "closed_at"])

        complaint.save(update_fields=update_fields)

        ComplaintStatusHistory.objects.create(
            complaint=complaint,
            from_status=from_status,
            to_status=to_status,
            changed_by=actor,
            notes=notes,
            is_visible_to_citizen=is_visible_to_citizen,
        )

    record_audit_log(
        action="STATUS_TRANSITION",
        entity_type="Complaint",
        entity_id=complaint.id,
        user=actor,
        description=f"{complaint.reference_number}: {from_status} -> {to_status}",
        metadata={"from_status": from_status, "to_status": to_status, "notes": notes},
        request=request,
    )

    event_map = {
        ComplaintStatus.ACKNOWLEDGED: NotificationEventType.COMPLAINT_ACKNOWLEDGED,
        ComplaintStatus.VERIFIED: NotificationEventType.COMPLAINT_VERIFIED,
        ComplaintStatus.RESOLVED: NotificationEventType.COMPLAINT_RESOLVED,
        ComplaintStatus.REJECTED: NotificationEventType.COMPLAINT_REJECTED,
        ComplaintStatus.REOPENED: NotificationEventType.COMPLAINT_REOPENED,
        ComplaintStatus.ESCALATED: NotificationEventType.COMPLAINT_ESCALATED,
    }
    event_type = event_map.get(to_status, NotificationEventType.STATUS_UPDATED)
    if is_visible_to_citizen and complaint.citizen_id != getattr(actor, "id", None):
        send_notification(
            recipient=complaint.citizen,
            complaint=complaint,
            event_type=event_type,
            title=f"Status Updated ({complaint.reference_number}): {to_status.replace('_', ' ').title()}",
            message=notes or f"Your complaint status changed from {from_status} to {to_status}.",
        )

    return complaint
