"""Complaint assignment and reassignment history models."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class ComplaintAssignment(TimeStampedModel):
    """Represents an active or past assignment of a complaint to a department and officer."""

    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("REASSIGNED", "Reassigned"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    complaint = models.ForeignKey(
        "complaints.Complaint", on_delete=models.CASCADE, related_name="assignments"
    )
    department = models.ForeignKey(
        "departments.Department", on_delete=models.PROTECT, related_name="assignments"
    )
    field_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="officer_assignments",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="assignments_created",
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="ACTIVE", db_index=True
    )
    comments = models.TextField(blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "cc_complaint_assignments"
        indexes = [
            models.Index(fields=["field_officer", "status"]),
            models.Index(fields=["department", "status"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        officer = self.field_officer.full_name if self.field_officer else "Unassigned"
        return f"{self.complaint.reference_number} -> {officer} ({self.status})"


class AssignmentHistory(TimeStampedModel):
    """Audit trail of assignment and reassignment events."""

    complaint = models.ForeignKey(
        "complaints.Complaint",
        on_delete=models.CASCADE,
        related_name="assignment_history",
    )
    previous_department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    new_department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    previous_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    new_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="+",
    )
    reason = models.TextField(blank=True)

    class Meta:
        db_table = "cc_assignment_history"
        ordering = ["-created_at"]
