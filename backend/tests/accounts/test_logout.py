import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, citizen):
    login_res = api_client.post(
        reverse("auth-login"),
        {"email": citizen.email, "password": "StrongPassword@123"},
        format="json",
    )
    access = login_res.data["tokens"]["access"]
    refresh = login_res.data["tokens"]["refresh"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    logout_res = api_client.post(
        reverse("auth-logout"), {"refresh": refresh}, format="json"
    )
    assert logout_res.status_code == 200

    # Refreshing with blacklisted token must fail
    refresh_res = api_client.post(
        reverse("token-refresh"), {"refresh": refresh}, format="json"
    )
    assert refresh_res.status_code == 401
