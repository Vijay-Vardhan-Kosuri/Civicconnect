import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_super_admin_can_create_ward(auth_client, super_admin, municipality, zone):
    client = auth_client(super_admin)
    res = client.post(
        reverse("wards-list"),
        {
            "municipality": municipality.id,
            "zone": zone.id,
            "name": "Nehru Nagar",
            "ward_number": "W-09",
            "postal_code": "400009",
        },
        format="json",
    )
    assert res.status_code == 201


@pytest.mark.django_db
def test_duplicate_ward_number_in_same_municipality_rejected(
    auth_client, super_admin, municipality, ward
):
    client = auth_client(super_admin)
    res = client.post(
        reverse("wards-list"),
        {
            "municipality": municipality.id,
            "name": "Duplicate",
            "ward_number": ward.ward_number,
        },
        format="json",
    )
    assert res.status_code == 400
