import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_super_admin_manages_system_settings(auth_client, super_admin, municipal_admin):
    res = auth_client(super_admin).post(
        reverse("system-settings-list"),
        {"key": "MAX_REOPEN_COUNT", "value": "3", "category": "GENERAL"},
        format="json",
    )
    assert res.status_code == 201
    assert auth_client(municipal_admin).get(reverse("system-settings-list")).status_code == 403
