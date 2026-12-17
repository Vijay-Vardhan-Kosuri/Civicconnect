"""Citizen feedback and independent grievance review models."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.models import TimeStampedModel


class Feedback(TimeStampedModel):
    """Citizen feedback and satisfaction rating after complaint resolution."""

    complaint = models.OneToOneField(
        "complaints.Complaint", on_delete=models.CASCADE, related_name="feedback"
    )
    citizen = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submitted_feedbacks",
    )
    resolution_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    satisfaction_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    officer_professionalism_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)], null=True, blank=True
    )
    resolution_quality = models.CharField(
        max_length=30,
        choices=[
            ("EXCELLENT", "Excellent"),
            ("GOOD", "Good"),
            ("AVERAGE", "Average"),
            ("POOR", "Poor"),
        ],
        default="GOOD",
    )
    comments = models.TextField(blank=True)
    is_disputed = models.BooleanField(default=False)
    dispute_reason = models.TextField(blank=True)

    class Meta:
        db_table = "cc_feedbacks"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Feedback({self.complaint.reference_number}, rating={self.resolution_rating})"


class ComplaintReview(TimeStampedModel):
    """Independent Grievance Reviewer assessment for disputed or rejected complaints."""

    DECISION_CHOICES = [
        ("PENDING", "Pending Review"),
        ("UPHELD", "Original Decision Upheld"),
        ("REOPEN_RECOMMENDED", "Reopen Recommended"),
        ("CORRECTIVE_ACTION", "Corrective Action Ordered"),
        ("FORWARDED_INVESTIGATION", "Forwarded for Further Investigation"),
    ]

    complaint = models.ForeignKey(
        "complaints.Complaint", on_delete=models.CASCADE, related_name="reviews"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="conducted_reviews",
    )
    decision = models.CharField(
        max_length=35, choices=DECISION_CHOICES, default="PENDING", db_index=True
    )
    findings = models.TextField()
    recommended_action = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "cc_complaint_reviews"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Review({self.complaint.reference_number}, {self.decision})"
