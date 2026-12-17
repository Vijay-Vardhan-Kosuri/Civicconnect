import pytest
from django.urls import reverse
from apps.accounts.models import RoleCode, User


@pytest.mark.django_db
def test_citizen_registration_creates_user_and_returns_tokens(api_client, roles, municipality, ward):
    url = reverse("auth-register")
    payload = {
        "full_name": "Aarav Mehta",
        "email": "aarav@example.com",
        "phone_number": "+919876543210",
        "password": "SecurePassword@2026",
        "confirm_password": "SecurePassword@2026",
        "address": "14 Gandhi Nagar",
        "municipality": municipality.id,
        "ward": ward.id,
    }
    res = api_client.post(url, payload, format="json")
    assert res.status_code == 201
    assert res.data["user"]["role_code"] == RoleCode.CITIZEN
    assert "access" in res.data["tokens"]
    assert "refresh" in res.data["tokens"]
    assert User.objects.filter(email="aarav@example.com").exists()


@pytest.mark.django_db
def test_citizen_registration_rejects_mismatched_passwords(api_client, roles, municipality, ward):
    url = reverse("auth-register")
    payload = {
        "full_name": "Test Citizen",
        "email": "mismatch@example.com",
        "phone_number": "+919876543211",
        "password": "SecurePassword@2026",
        "confirm_password": "DifferentPassword@2026",
        "address": "14 Gandhi Nagar",
        "municipality": municipality.id,
        "ward": ward.id,
    }
    res = api_client.post(url, payload, format="json")
    assert res.status_code == 400


@pytest.mark.django_db
def test_citizen_registration_rejects_ward_from_other_municipality(
    api_client, roles, municipality, second_ward
):
    url = reverse("auth-register")
    payload = {
        "full_name": "Cross Muni",
        "email": "cross@example.com",
        "phone_number": "+919876543212",
        "password": "SecurePassword@2026",
        "confirm_password": "SecurePassword@2026",
        "address": "14 Gandhi Nagar",
        "municipality": municipality.id,
        "ward": second_ward.id,
    }
    res = api_client.post(url, payload, format="json")
    assert res.status_code == 400
