import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_user_sessions_recorded_on_login(api_client, citizen):
    login_res = api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "StrongPassword@123"},
        format="json",
    )
    access = login_res.data["tokens"]["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    res = api_client.get(reverse("sessions-list"))
    assert res.status_code == 200
    assert res.data["count"] >= 1
