"""Immutable audit trail models for CivicConnect."""

from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """Stores security-sensitive and administrative actions across the platform."""

    ACTION_CHOICES = [
        ("LOGIN_SUCCESS", "Login Success"),
        ("LOGIN_FAILED", "Login Failed"),
        ("LOGOUT", "Logout"),
        ("ACCOUNT_CREATED", "Account Created"),
        ("ACCOUNT_UPDATED", "Account Updated"),
        ("ROLE_CHANGED", "Role Changed"),
        ("PERMISSION_CHANGED", "Permission Changed"),
        ("COMPLAINT_CREATED", "Complaint Created"),
        ("COMPLAINT_UPDATED", "Complaint Updated"),
        ("COMPLAINT_ASSIGNED", "Complaint Assigned"),
        ("STATUS_TRANSITION", "Status Transition"),
        ("RESOLUTION_SUBMITTED", "Resolution Submitted"),
        ("RESOLUTION_APPROVED", "Resolution Approved"),
        ("RESOLUTION_REJECTED", "Resolution Rejected"),
        ("ESCALATION_TRIGGERED", "Escalation Triggered"),
        ("FEEDBACK_SUBMITTED", "Feedback Submitted"),
        ("REVIEW_RECORDED", "Review Recorded"),
        ("ADMIN_ACTION", "Administrative Action"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=50, choices=ACTION_CHOICES, db_index=True)
    entity_type = models.CharField(max_length=80, db_index=True)
    entity_id = models.CharField(max_length=64, blank=True, db_index=True)
    description = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "cc_audit_logs"
        indexes = [
            models.Index(fields=["entity_type", "entity_id"]),
            models.Index(fields=["user", "created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        actor = self.user.email if self.user else "System"
        return f"[{self.created_at}] {actor} - {self.action} ({self.entity_type}:{self.entity_id})"
