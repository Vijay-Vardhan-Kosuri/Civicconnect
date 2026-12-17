import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_jwt_refresh_issues_new_access_token(api_client, citizen):
    login_res = api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "StrongPassword@123"},
        format="json",
    )
    refresh_token = login_res.data["tokens"]["refresh"]
    res = api_client.post(
        reverse("token-refresh"), {"refresh": refresh_token}, format="json"
    )
    assert res.status_code == 200
    assert "access" in res.data


@pytest.mark.django_db
def test_jwt_refresh_rejects_invalid_token(api_client):
    res = api_client.post(
        reverse("token-refresh"), {"refresh": "invalid.jwt.token"}, format="json"
    )
    assert res.status_code == 401
