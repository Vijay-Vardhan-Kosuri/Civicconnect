import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_account_locks_after_five_failed_attempts(api_client, citizen):
    url = reverse("auth-login")
    for _ in range(5):
        res = api_client.post(
            url, {"email": citizen.email, "password": "WrongPassword!"}, format="json"
        )
        assert res.status_code == 401

    citizen.refresh_from_db()
    assert citizen.is_locked() is True

    # Even with the right password, locked account cannot log in
    res = api_client.post(
        url, {"email": citizen.email, "password": "StrongPassword@123"}, format="json"
    )
    assert res.status_code == 401
