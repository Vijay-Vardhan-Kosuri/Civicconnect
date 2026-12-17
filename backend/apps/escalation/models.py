"""Configurable SLA policies, escalation rules, and escalation events."""
from django.conf import settings
from django.db import models
from apps.complaints.models import ComplaintPriority
from apps.core.models import SoftDeleteModel, TimeStampedModel


class SLAPolicy(SoftDeleteModel):
    """Configurable resolution target per category and priority."""

    TARGET_TYPE_CHOICES = [
        ("CALENDAR_HOURS", "Calendar Hours"),
        ("WORKING_HOURS", "Working Hours (Mon-Fri 9am-5pm)"),
    ]

    name = models.CharField(max_length=120)
    category = models.ForeignKey(
        "complaints.ComplaintCategory",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="sla_policies",
    )
    priority = models.CharField(
        max_length=20, choices=ComplaintPriority.choices, db_index=True
    )
    target_hours = models.PositiveIntegerField(
        help_text="Target resolution duration in hours."
    )
    warning_threshold_percent = models.PositiveSmallIntegerField(default=75)
    target_type = models.CharField(
        max_length=20, choices=TARGET_TYPE_CHOICES, default="CALENDAR_HOURS"
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "cc_sla_policies"
        unique_together = [("category", "priority")]
        ordering = ["priority", "target_hours"]

    def __str__(self):
        cat = self.category.name if self.category else "Default"
        return f"{cat} - {self.priority}: {self.target_hours}h ({self.target_type})"


class EscalationRule(SoftDeleteModel):
    """Defines automatic escalation tiers when complaints breach SLA."""

    name = models.CharField(max_length=120)
    level = models.PositiveSmallIntegerField(default=1)
    overdue_hours_threshold = models.PositiveIntegerField(default=0)
    escalate_to_role = models.CharField(max_length=40, default="MUNICIPAL_ADMIN")
    notify_department_admin = models.BooleanField(default=True)
    notify_municipal_admin = models.BooleanField(default=True)
    notify_super_admin = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_escalation_rules"
        ordering = ["level", "overdue_hours_threshold"]

    def __str__(self):
        return f"Level {self.level}: {self.name} (+{self.overdue_hours_threshold}h)"


class EscalationEvent(TimeStampedModel):
    """Records every manual or automatic complaint escalation."""

    complaint = models.ForeignKey(
        "complaints.Complaint", on_delete=models.CASCADE, related_name="escalations"
    )
    rule = models.ForeignKey(
        EscalationRule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="events",
    )
    escalation_level = models.PositiveSmallIntegerField(default=1)
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_escalations",
    )
    is_automatic = models.BooleanField(default=True)
    reason = models.TextField()
    acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="acknowledged_escalations",
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "cc_escalation_events"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Escalation L{self.escalation_level} ({self.complaint.reference_number})"
