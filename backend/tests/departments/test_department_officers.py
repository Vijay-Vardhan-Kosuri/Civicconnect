import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_list_department_officers_includes_workload(
    auth_client, dept_admin, department, field_officer
):
    client = auth_client(dept_admin)
    res = client.get(reverse("departments-officers", args=[department.id]))
    assert res.status_code == 200
    assert len(res.data) == 1
    assert res.data[0]["id"] == field_officer.id
    assert "active_assignments" in res.data[0]
