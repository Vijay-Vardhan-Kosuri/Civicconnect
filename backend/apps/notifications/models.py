"""Notification and NotificationPreference models for CivicConnect."""
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class NotificationEventType(models.TextChoices):
    COMPLAINT_SUBMITTED = "COMPLAINT_SUBMITTED", "Complaint Submitted"
    COMPLAINT_ACKNOWLEDGED = "COMPLAINT_ACKNOWLEDGED", "Complaint Acknowledged"
    COMPLAINT_VERIFIED = "COMPLAINT_VERIFIED", "Complaint Verified"
    INFO_REQUESTED = "INFO_REQUESTED", "Additional Information Requested"
    COMPLAINT_ASSIGNED = "COMPLAINT_ASSIGNED", "Complaint Assigned"
    OFFICER_REASSIGNED = "OFFICER_REASSIGNED", "Officer Assignment Changed"
    STATUS_UPDATED = "STATUS_UPDATED", "Complaint Status Updated"
    COMPLAINT_ESCALATED = "COMPLAINT_ESCALATED", "Complaint Escalated"
    RESOLUTION_SUBMITTED = "RESOLUTION_SUBMITTED", "Resolution Submitted"
    COMPLAINT_RESOLVED = "COMPLAINT_RESOLVED", "Complaint Resolved"
    COMPLAINT_REJECTED = "COMPLAINT_REJECTED", "Complaint Rejected"
    COMPLAINT_REOPENED = "COMPLAINT_REOPENED", "Complaint Reopened"
    FEEDBACK_SUBMITTED = "FEEDBACK_SUBMITTED", "Feedback Submitted"


class Notification(TimeStampedModel):
    """In-app, email, and optional SMS notification records."""

    CHANNELS = [
        ("IN_APP", "In-App"),
        ("EMAIL", "Email"),
        ("SMS", "SMS"),
    ]
    DELIVERY_STATUS = [
        ("PENDING", "Pending"),
        ("SENT", "Sent"),
        ("SKIPPED_UNCONFIGURED", "Skipped (Provider Not Configured)"),
        ("FAILED", "Failed"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    complaint = models.ForeignKey(
        "complaints.Complaint",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    event_type = models.CharField(
        max_length=40, choices=NotificationEventType.choices, db_index=True
    )
    channel = models.CharField(max_length=20, choices=CHANNELS, default="IN_APP")
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    delivery_status = models.CharField(
        max_length=30, choices=DELIVERY_STATUS, default="SENT"
    )
    delivery_detail = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "cc_notifications"
        indexes = [
            models.Index(fields=["recipient", "is_read", "created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.channel}] {self.recipient.email} - {self.title}"


class NotificationPreference(TimeStampedModel):
    """User-configurable notification channel preferences."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preference",
    )
    in_app_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    escalation_alerts = models.BooleanField(default=True)
    assignment_alerts = models.BooleanField(default=True)
    status_update_alerts = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_notification_preferences"
