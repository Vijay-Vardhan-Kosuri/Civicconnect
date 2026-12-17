import pytest
from django.urls import reverse
from apps.accounts.models import Permission


@pytest.mark.django_db
def test_super_admin_can_view_permissions(auth_client, super_admin):
    Permission.objects.create(code="complaints.verify", name="Verify", module="complaints")
    client = auth_client(super_admin)
    res = client.get(reverse("permissions-list"))
    assert res.status_code == 200
    assert res.data["count"] >= 1


@pytest.mark.django_db
def test_dept_admin_cannot_view_system_permissions(auth_client, dept_admin):
    client = auth_client(dept_admin)
    res = client.get(reverse("permissions-list"))
    assert res.status_code == 403
