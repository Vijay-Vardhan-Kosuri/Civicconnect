import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_dept_admin_assigns_complaint_to_field_officer(
    auth_client, dept_admin, complaint, department, field_officer
):
    client = auth_client(dept_admin)
    client.post(reverse("complaints-verify", args=[complaint.id]), {}, format="json")
    res = client.post(
        reverse("assignments-list"),
        {
            "complaint": complaint.id,
            "department": department.id,
            "field_officer": field_officer.id,
            "comments": "Inspect immediately",
        },
        format="json",
    )
    assert res.status_code == 201
    complaint.refresh_from_db()
    assert complaint.assigned_officer == field_officer
    assert complaint.status == ComplaintStatus.ASSIGNED
