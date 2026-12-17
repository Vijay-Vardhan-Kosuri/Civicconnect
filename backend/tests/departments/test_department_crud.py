import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_municipal_admin_can_create_department(auth_client, municipal_admin, municipality):
    client = auth_client(municipal_admin)
    res = client.post(
        reverse("departments-list"),
        {
            "municipality": municipality.id,
            "name": "Streetlight Maintenance",
            "code": "LIGHTS",
            "contact_email": "lights@civic.gov",
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["code"] == "LIGHTS"


@pytest.mark.django_db
def test_citizen_cannot_create_department(auth_client, citizen, municipality):
    client = auth_client(citizen)
    res = client.post(
        reverse("departments-list"),
        {"municipality": municipality.id, "name": "Test", "code": "TST"},
        format="json",
    )
    assert res.status_code == 403
