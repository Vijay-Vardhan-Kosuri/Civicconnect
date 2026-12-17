import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_officer_workload_reflects_active_assignments(
    auth_client, dept_admin, complaint, department, field_officer
):
    client = auth_client(dept_admin)
    client.post(
        reverse("assignments-list"),
        {"complaint": complaint.id, "department": department.id, "field_officer": field_officer.id},
        format="json",
    )
    res = client.get(reverse("departments-officers", args=[department.id]))
    assert res.status_code == 200
    assert res.data[0]["active_assignments"] == 1
