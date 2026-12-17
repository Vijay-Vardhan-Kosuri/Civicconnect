"""Field officer activities, investigation notes, and resolution submission models."""
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class FieldOfficerActivity(TimeStampedModel):
    """Logs field investigation notes, site visits, and progress updates."""

    ACTIVITY_TYPES = [
        ("SITE_VISIT", "Site Visit"),
        ("INVESTIGATION_NOTE", "Investigation Note"),
        ("PROGRESS_UPDATE", "Progress Update"),
        ("INFO_REQUESTED", "Information Requested"),
        ("COMPLETION_PREP", "Completion Preparation"),
    ]

    complaint = models.ForeignKey(
        "complaints.Complaint", on_delete=models.CASCADE, related_name="field_activities"
    )
    officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="field_activities",
    )
    activity_type = models.CharField(
        max_length=30, choices=ACTIVITY_TYPES, default="PROGRESS_UPDATE"
    )
    notes = models.TextField()
    is_visible_to_citizen = models.BooleanField(default=True)
    captured_latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    captured_longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )

    class Meta:
        db_table = "cc_field_officer_activities"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.complaint.reference_number} - {self.activity_type} by {self.officer.full_name}"


class ResolutionSubmission(TimeStampedModel):
    """Formal resolution evidence submitted by a Field Officer for Department Admin approval."""

    APPROVAL_STATUS = [
        ("PENDING", "Pending Review"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    complaint = models.ForeignKey(
        "complaints.Complaint",
        on_delete=models.CASCADE,
        related_name="resolution_submissions",
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submitted_resolutions",
    )
    resolution_description = models.TextField()
    work_completed_at = models.DateTimeField()
    observations = models.TextField(blank=True)
    approval_status = models.CharField(
        max_length=20, choices=APPROVAL_STATUS, default="PENDING", db_index=True
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_resolutions",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_comments = models.TextField(blank=True)

    class Meta:
        db_table = "cc_resolution_submissions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Resolution({self.complaint.reference_number}, {self.approval_status})"
