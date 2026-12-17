"""Complaint categories, grievances, and status lifecycle models."""
from django.conf import settings
from django.db import models, transaction
from django.utils import timezone
from apps.core.models import SoftDeleteModel, TimeStampedModel


class ComplaintStatus(models.TextChoices):
    SUBMITTED = "SUBMITTED", "Submitted"
    ACKNOWLEDGED = "ACKNOWLEDGED", "Acknowledged"
    UNDER_VERIFICATION = "UNDER_VERIFICATION", "Under Verification"
    VERIFIED = "VERIFIED", "Verified"
    ASSIGNED = "ASSIGNED", "Assigned"
    UNDER_INVESTIGATION = "UNDER_INVESTIGATION", "Under Investigation"
    IN_PROGRESS = "IN_PROGRESS", "In Progress"
    ON_HOLD = "ON_HOLD", "On Hold"
    RESOLUTION_SUBMITTED = "RESOLUTION_SUBMITTED", "Resolution Submitted"
    RESOLVED = "RESOLVED", "Resolved"
    CLOSED = "CLOSED", "Closed"
    REJECTED = "REJECTED", "Rejected"
    REOPENED = "REOPENED", "Reopened"
    ESCALATED = "ESCALATED", "Escalated"


class ComplaintPriority(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"
    CRITICAL = "CRITICAL", "Critical"


VALID_STATUS_TRANSITIONS = {
    ComplaintStatus.SUBMITTED: {
        ComplaintStatus.ACKNOWLEDGED,
        ComplaintStatus.UNDER_VERIFICATION,
        ComplaintStatus.VERIFIED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.ACKNOWLEDGED: {
        ComplaintStatus.UNDER_VERIFICATION,
        ComplaintStatus.VERIFIED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.UNDER_VERIFICATION: {
        ComplaintStatus.VERIFIED,
        ComplaintStatus.ON_HOLD,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.VERIFIED: {
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.ASSIGNED: {
        ComplaintStatus.UNDER_INVESTIGATION,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.ON_HOLD,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.UNDER_INVESTIGATION: {
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.ON_HOLD,
        ComplaintStatus.RESOLUTION_SUBMITTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.IN_PROGRESS: {
        ComplaintStatus.ON_HOLD,
        ComplaintStatus.RESOLUTION_SUBMITTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.ON_HOLD: {
        ComplaintStatus.UNDER_VERIFICATION,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.UNDER_INVESTIGATION,
        ComplaintStatus.ESCALATED,
        ComplaintStatus.REJECTED,
    },
    ComplaintStatus.RESOLUTION_SUBMITTED: {
        ComplaintStatus.RESOLVED,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.UNDER_INVESTIGATION,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.RESOLVED: {
        ComplaintStatus.CLOSED,
        ComplaintStatus.REOPENED,
    },
    ComplaintStatus.CLOSED: {
        ComplaintStatus.REOPENED,
    },
    ComplaintStatus.REJECTED: {
        ComplaintStatus.REOPENED,
    },
    ComplaintStatus.REOPENED: {
        ComplaintStatus.UNDER_VERIFICATION,
        ComplaintStatus.VERIFIED,
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.UNDER_INVESTIGATION,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.ESCALATED: {
        ComplaintStatus.UNDER_VERIFICATION,
        ComplaintStatus.VERIFIED,
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.UNDER_INVESTIGATION,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.RESOLUTION_SUBMITTED,
        ComplaintStatus.RESOLVED,
    },
}


class ComplaintCategory(SoftDeleteModel):
    """Configurable civic grievance category."""

    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=40, unique=True, db_index=True)
    description = models.TextField(blank=True)
    default_department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="default_categories",
    )
    icon_name = models.CharField(max_length=60, default="AlertCircle")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "cc_complaint_categories"
        verbose_name_plural = "Complaint Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ComplaintSubcategory(SoftDeleteModel):
    """Subcategory belonging to a ComplaintCategory."""

    category = models.ForeignKey(
        ComplaintCategory, on_delete=models.CASCADE, related_name="subcategories"
    )
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=40)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_complaint_subcategories"
        unique_together = [("category", "code")]
        ordering = ["category__name", "name"]

    def __str__(self):
        return f"{self.category.name} / {self.name}"


class Complaint(SoftDeleteModel):
    """Core civic grievance record."""

    CONTACT_METHODS = [
        ("EMAIL", "Email"),
        ("SMS", "SMS"),
        ("IN_APP", "In-App"),
    ]

    reference_number = models.CharField(
        max_length=32, unique=True, db_index=True, editable=False
    )
    citizen = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submitted_complaints",
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(
        ComplaintCategory, on_delete=models.PROTECT, related_name="complaints"
    )
    subcategory = models.ForeignKey(
        ComplaintSubcategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="complaints",
    )
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="complaints",
    )
    municipality = models.ForeignKey(
        "locations.Municipality",
        on_delete=models.PROTECT,
        related_name="complaints",
    )
    ward = models.ForeignKey(
        "locations.Ward",
        on_delete=models.PROTECT,
        related_name="complaints",
    )
    exact_location = models.CharField(max_length=255)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    status = models.CharField(
        max_length=30,
        choices=ComplaintStatus.choices,
        default=ComplaintStatus.SUBMITTED,
        db_index=True,
    )
    priority = models.CharField(
        max_length=20,
        choices=ComplaintPriority.choices,
        default=ComplaintPriority.MEDIUM,
        db_index=True,
    )
    preferred_contact_method = models.CharField(
        max_length=20, choices=CONTACT_METHODS, default="EMAIL"
    )

    assigned_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_complaints",
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_complaints",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)

    sla_start_at = models.DateTimeField(null=True, blank=True)
    expected_resolution_at = models.DateTimeField(null=True, blank=True, db_index=True)
    is_overdue = models.BooleanField(default=False, db_index=True)
    escalation_level = models.PositiveSmallIntegerField(default=0)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    reopened_count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "cc_complaints"
        indexes = [
            models.Index(fields=["municipality", "status"]),
            models.Index(fields=["department", "status"]),
            models.Index(fields=["citizen", "status"]),
            models.Index(fields=["assigned_officer", "status"]),
            models.Index(fields=["ward", "category"]),
            models.Index(fields=["created_at", "status"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference_number} - {self.title[:50]}"

    def can_transition_to(self, new_status):
        allowed = VALID_STATUS_TRANSITIONS.get(self.status, set())
        return new_status in allowed

    @classmethod
    def generate_reference_number(cls):
        year = timezone.now().year
        prefix = f"CC-{year}-"
        with transaction.atomic():
            last = (
                cls.all_objects.select_for_update()
                .filter(reference_number__startswith=prefix)
                .order_by("-reference_number")
                .first()
            )
            if last:
                try:
                    seq = int(last.reference_number.split("-")[-1]) + 1
                except ValueError:
                    seq = 1
            else:
                seq = 1
            return f"{prefix}{seq:06d}"

    def save(self, *args, **kwargs):
        if not self.reference_number:
            self.reference_number = self.generate_reference_number()
        if not self.sla_start_at:
            self.sla_start_at = timezone.now()
        super().save(*args, **kwargs)


class ComplaintStatusHistory(TimeStampedModel):
    """Immutable log of every status transition on a complaint."""

    complaint = models.ForeignKey(
        Complaint, on_delete=models.CASCADE, related_name="status_history"
    )
    from_status = models.CharField(
        max_length=30, choices=ComplaintStatus.choices, null=True, blank=True
    )
    to_status = models.CharField(max_length=30, choices=ComplaintStatus.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="complaint_status_changes",
    )
    notes = models.TextField(blank=True)
    is_visible_to_citizen = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_complaint_status_history"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.complaint.reference_number}: {self.from_status} -> {self.to_status}"
