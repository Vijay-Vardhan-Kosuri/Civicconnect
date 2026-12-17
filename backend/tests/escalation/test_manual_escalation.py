import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_dept_admin_can_manually_escalate_complaint(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("complaints-escalate", args=[complaint.id]),
        {"reason": "Requires immediate municipal intervention."},
        format="json",
    )
    assert res.status_code == 200
    assert res.data["escalation_level"] == 1
