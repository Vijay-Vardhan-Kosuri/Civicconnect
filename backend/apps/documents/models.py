"""Attachment and evidence document models with secure upload validation."""
import os
import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from apps.core.models import TimeStampedModel


def attachment_upload_path(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    return f"complaints/{instance.complaint_id}/{instance.attachment_type.lower()}/{uuid.uuid4().hex}{ext}"


def validate_upload_file(file_obj):
    max_bytes = getattr(settings, "MAX_UPLOAD_SIZE_BYTES", 10 * 1024 * 1024)
    if file_obj.size > max_bytes:
        raise ValidationError(f"File size exceeds {max_bytes // (1024 * 1024)} MB limit.")
    allowed_types = getattr(
        settings,
        "ALLOWED_UPLOAD_MIME_TYPES",
        ["image/jpeg", "image/png", "image/webp", "application/pdf"],
    )
    content_type = getattr(file_obj, "content_type", None)
    if content_type and content_type not in allowed_types:
        raise ValidationError(f"Unsupported file type: {content_type}.")


class ComplaintAttachment(TimeStampedModel):
    """Stores complaint photos, supporting documents, and before/after resolution evidence."""

    ATTACHMENT_TYPES = [
        ("COMPLAINT_PHOTO", "Complaint Photo"),
        ("SUPPORTING_DOC", "Supporting Document"),
        ("BEFORE_PHOTO", "Before Work Photo"),
        ("AFTER_PHOTO", "After Work Photo"),
        ("RESOLUTION_DOC", "Resolution Document"),
    ]

    complaint = models.ForeignKey(
        "complaints.Complaint", on_delete=models.CASCADE, related_name="attachments"
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_attachments",
    )
    resolution_submission = models.ForeignKey(
        "field_operations.ResolutionSubmission",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attachments",
    )
    attachment_type = models.CharField(
        max_length=30, choices=ATTACHMENT_TYPES, default="COMPLAINT_PHOTO"
    )
    file = models.FileField(
        upload_to=attachment_upload_path, validators=[validate_upload_file]
    )
    original_filename = models.CharField(max_length=255)
    mime_type = models.CharField(max_length=100, blank=True)
    file_size = models.PositiveIntegerField(default=0)
    caption = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "cc_complaint_attachments"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.complaint.reference_number} - {self.original_filename}"
