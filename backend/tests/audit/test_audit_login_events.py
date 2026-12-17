import pytest
from django.urls import reverse
from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_login_success_and_failure_recorded_in_audit_log(api_client, citizen):
    api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "WrongPassword"},
        format="json",
    )
    api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "StrongPassword@123"},
        format="json",
    )
    assert AuditLog.objects.filter(action="LOGIN_FAILED").exists()
    assert AuditLog.objects.filter(action="LOGIN_SUCCESS", user=citizen).exists()
