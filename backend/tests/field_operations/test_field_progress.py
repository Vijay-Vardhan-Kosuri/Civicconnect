import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_field_officer_progress_update_transitions_from_assigned(
    auth_client, field_officer, complaint
):
    complaint.assigned_officer = field_officer
    complaint.status = ComplaintStatus.ASSIGNED
    complaint.save(update_fields=["assigned_officer", "status"])

    client = auth_client(field_officer)
    res = client.post(
        reverse("field-progress", args=[complaint.id]),
        {"activity_type": "PROGRESS_UPDATE", "notes": "Crew arrived on site."},
        format="json",
    )
    assert res.status_code == 201
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.UNDER_INVESTIGATION
