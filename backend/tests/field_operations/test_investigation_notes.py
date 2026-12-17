import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_field_officer_can_record_and_list_investigation_notes(
    auth_client, field_officer, complaint
):
    complaint.assigned_officer = field_officer
    complaint.status = ComplaintStatus.IN_PROGRESS
    complaint.save(update_fields=["assigned_officer", "status"])

    client = auth_client(field_officer)
    client.post(
        reverse("field-progress", args=[complaint.id]),
        {"activity_type": "INVESTIGATION_NOTE", "notes": "Sub-base damaged by water leak."},
        format="json",
    )
    res = client.get(reverse("field-progress", args=[complaint.id]))
    assert res.status_code == 200
    assert len(res.data) == 1
    assert "Sub-base" in res.data[0]["notes"]
