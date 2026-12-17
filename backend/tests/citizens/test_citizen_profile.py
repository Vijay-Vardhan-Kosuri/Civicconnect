import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_can_view_and_update_profile(auth_client, citizen):
    client = auth_client(citizen)
    url = reverse("citizen-profile")
    res = client.get(url)
    assert res.status_code == 200
    assert res.data["user"]["email"] == citizen.email

    patch_res = client.patch(
        url,
        {"landmark": "Near City Park", "pincode": "400001", "full_name": "Updated Citizen"},
        format="json",
    )
    assert patch_res.status_code == 200
    assert patch_res.data["landmark"] == "Near City Park"
    assert patch_res.data["user"]["full_name"] == "Updated Citizen"
