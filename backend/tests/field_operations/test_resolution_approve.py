import pytest
from django.urls import reverse
from django.utils import timezone
from apps.complaints.models import ComplaintStatus
from apps.field_operations.models import ResolutionSubmission


@pytest.mark.django_db
def test_dept_admin_approves_resolution_and_marks_complaint_resolved(
    auth_client, dept_admin, field_officer, complaint
):
    complaint.assigned_officer = field_officer
    complaint.status = ComplaintStatus.RESOLUTION_SUBMITTED
    complaint.save(update_fields=["assigned_officer", "status"])

    sub = ResolutionSubmission.objects.create(
        complaint=complaint,
        submitted_by=field_officer,
        resolution_description="Repaired road.",
        work_completed_at=timezone.now(),
    )
    client = auth_client(dept_admin)
    res = client.post(
        reverse("resolutions-approve", args=[sub.id]),
        {"comments": "Verified and approved."},
        format="json",
    )
    assert res.status_code == 200
    assert res.data["approval_status"] == "APPROVED"
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.RESOLVED
    assert complaint.resolved_at is not None
