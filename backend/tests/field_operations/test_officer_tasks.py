import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_field_officer_views_assigned_tasks(
    auth_client, field_officer, other_officer, complaint
):
    complaint.assigned_officer = field_officer
    complaint.status = ComplaintStatus.ASSIGNED
    complaint.save(update_fields=["assigned_officer", "status"])

    client = auth_client(field_officer)
    res = client.get(reverse("field-tasks"), {"status": "pending"})
    assert res.status_code == 200
    assert len(res.data) == 1
    assert res.data[0]["id"] == complaint.id
