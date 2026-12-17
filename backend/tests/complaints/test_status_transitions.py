import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_valid_status_transitions_create_history(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    res1 = client.post(
        reverse("complaints-transition", args=[complaint.id]),
        {"status": ComplaintStatus.ACKNOWLEDGED, "notes": "Received by desk"},
        format="json",
    )
    assert res1.status_code == 200
    assert res1.data["status"] == ComplaintStatus.ACKNOWLEDGED

    res2 = client.post(
        reverse("complaints-transition", args=[complaint.id]),
        {"status": ComplaintStatus.UNDER_VERIFICATION, "notes": "Checking ward"},
        format="json",
    )
    assert res2.status_code == 200
    assert res2.data["status"] == ComplaintStatus.UNDER_VERIFICATION
    assert complaint.status_history.count() == 2
