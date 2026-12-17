import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_assignment_history_records_officer_changes(
    auth_client, dept_admin, complaint, department, field_officer
):
    client = auth_client(dept_admin)
    client.post(
        reverse("assignments-list"),
        {
            "complaint": complaint.id,
            "department": department.id,
            "field_officer": field_officer.id,
            "comments": "Initial allocation",
        },
        format="json",
    )
    res = client.get(reverse("assignments-history"), {"complaint": complaint.id})
    assert res.status_code == 200
    assert len(res.data) == 1
    assert res.data[0]["new_officer"] == field_officer.id
