import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_authenticated_user_can_change_password(auth_client, citizen):
    client = auth_client(citizen)
    res = client.post(
        reverse("auth-change-password"),
        {
            "current_password": "StrongPassword@123",
            "new_password": "NewStrongPassword@2026",
            "confirm_password": "NewStrongPassword@2026",
        },
        format="json",
    )
    assert res.status_code == 200
    citizen.refresh_from_db()
    assert citizen.check_password("NewStrongPassword@2026") is True


@pytest.mark.django_db
def test_change_password_rejects_wrong_current_password(auth_client, citizen):
    client = auth_client(citizen)
    res = client.post(
        reverse("auth-change-password"),
        {
            "current_password": "WrongPassword",
            "new_password": "NewStrongPassword@2026",
            "confirm_password": "NewStrongPassword@2026",
        },
        format="json",
    )
    assert res.status_code == 400
