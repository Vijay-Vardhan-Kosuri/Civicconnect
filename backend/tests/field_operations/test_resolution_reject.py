import pytest
from django.urls import reverse
from django.utils import timezone
from apps.complaints.models import ComplaintStatus
from apps.field_operations.models import ResolutionSubmission


@pytest.mark.django_db
def test_dept_admin_rejects_resolution_returns_complaint_to_in_progress(
    auth_client, dept_admin, field_officer, complaint
):
    complaint.assigned_officer = field_officer
    complaint.status = ComplaintStatus.RESOLUTION_SUBMITTED
    complaint.save(update_fields=["assigned_officer", "status"])

    sub = ResolutionSubmission.objects.create(
        complaint=complaint,
        submitted_by=field_officer,
        resolution_description="Partial patch.",
        work_completed_at=timezone.now(),
    )
    client = auth_client(dept_admin)
    res = client.post(
        reverse("resolutions-reject", args=[sub.id]),
        {"comments": "Photo evidence is blurry; please re-upload."},
        format="json",
    )
    assert res.status_code == 200
    assert res.data["approval_status"] == "REJECTED"
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.IN_PROGRESS
