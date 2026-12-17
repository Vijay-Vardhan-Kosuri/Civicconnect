import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_login_success_returns_jwt_and_user_profile(api_client, citizen):
    res = api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "StrongPassword@123"},
        format="json",
    )
    assert res.status_code == 200
    assert res.data["user"]["email"] == citizen.email
    assert "access" in res.data["tokens"]
    assert "refresh" in res.data["tokens"]


@pytest.mark.django_db
def test_login_invalid_password_returns_401(api_client, citizen):
    res = api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "WrongPassword!"},
        format="json",
    )
    assert res.status_code == 401


@pytest.mark.django_db
def test_inactive_user_cannot_login(api_client, citizen):
    citizen.is_active = False
    citizen.save(update_fields=["is_active"])
    res = api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "StrongPassword@123"},
        format="json",
    )
    assert res.status_code == 401
