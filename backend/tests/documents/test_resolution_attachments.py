import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from apps.field_operations.models import ResolutionSubmission


@pytest.mark.django_db
def test_field_officer_uploads_after_photo_for_resolution(
    auth_client, field_officer, complaint, settings, tmp_path
):
    settings.MEDIA_ROOT = tmp_path
    complaint.assigned_officer = field_officer
    complaint.save(update_fields=["assigned_officer"])
    sub = ResolutionSubmission.objects.create(
        complaint=complaint,
        submitted_by=field_officer,
        resolution_description="Done",
        work_completed_at=timezone.now(),
    )
    img = SimpleUploadedFile("after.png", b"\x89PNG\r\n\x1a\n", content_type="image/png")
    client = auth_client(field_officer)
    res = client.post(
        reverse("documents-list"),
        {
            "complaint": complaint.id,
            "resolution_submission": sub.id,
            "attachment_type": "AFTER_PHOTO",
            "file": img,
        },
        format="multipart",
    )
    assert res.status_code == 201
    assert res.data["resolution_submission"] == sub.id
