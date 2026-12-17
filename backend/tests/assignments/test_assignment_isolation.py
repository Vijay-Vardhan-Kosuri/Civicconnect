import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_dept_admin_cannot_assign_to_other_department(
    auth_client, dept_admin, complaint, second_department
):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("assignments-list"),
        {"complaint": complaint.id, "department": second_department.id},
        format="json",
    )
    assert res.status_code == 403
