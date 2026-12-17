import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_anyone_can_list_municipalities(api_client, municipality):
    res = api_client.get(reverse("municipalities-list"))
    assert res.status_code == 200
    assert res.data["count"] >= 1


@pytest.mark.django_db
def test_super_admin_can_create_municipality(auth_client, super_admin):
    client = auth_client(super_admin)
    res = client.post(
        reverse("municipalities-list"),
        {"name": "East City", "code": "EAST-C", "state": "Gujarat"},
        format="json",
    )
    assert res.status_code == 201


@pytest.mark.django_db
def test_citizen_cannot_create_municipality(auth_client, citizen):
    client = auth_client(citizen)
    res = client.post(
        reverse("municipalities-list"),
        {"name": "East City", "code": "EAST-C", "state": "Gujarat"},
        format="json",
    )
    assert res.status_code == 403
