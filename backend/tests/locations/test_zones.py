import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_super_admin_can_create_zone(auth_client, super_admin, municipality):
    client = auth_client(super_admin)
    res = client.post(
        reverse("zones-list"),
        {"municipality": municipality.id, "name": "West Zone", "code": "ZN-W"},
        format="json",
    )
    assert res.status_code == 201


@pytest.mark.django_db
def test_list_zones_filtered_by_municipality(api_client, zone, municipality):
    res = api_client.get(reverse("zones-list"), {"municipality": municipality.id})
    assert res.status_code == 200
    assert res.data["count"] == 1
