import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_only_super_admin_can_view_audit_logs(auth_client, super_admin, municipal_admin, citizen):
    assert auth_client(super_admin).get(reverse("audit-logs-list")).status_code == 200
    assert auth_client(municipal_admin).get(reverse("audit-logs-list")).status_code == 403
    assert auth_client(citizen).get(reverse("audit-logs-list")).status_code == 403
