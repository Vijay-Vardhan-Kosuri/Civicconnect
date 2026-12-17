import pytest
from django.urls import reverse
from django.utils import timezone
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_field_officer_submits_resolution_evidence(auth_client, field_officer, complaint):
    complaint.assigned_officer = field_officer
    complaint.status = ComplaintStatus.IN_PROGRESS
    complaint.save(update_fields=["assigned_officer", "status"])

    client = auth_client(field_officer)
    res = client.post(
        reverse("field-resolution", args=[complaint.id]),
        {
            "resolution_description": "Resurfaced pothole with hot-mix asphalt.",
            "work_completed_at": timezone.now().isoformat(),
            "observations": "Road reopened to traffic.",
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["approval_status"] == "PENDING"
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.RESOLUTION_SUBMITTED
