import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_super_admin_can_deactivate_department(auth_client, super_admin, department):
    client = auth_client(super_admin)
    res = client.post(reverse("departments-deactivate", args=[department.id]))
    assert res.status_code == 200
    department.refresh_from_db()
    assert department.is_active is False
