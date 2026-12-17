import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_wards_filtered_by_municipality(api_client, municipality, ward, second_ward):
    res = api_client.get(reverse("wards-list"), {"municipality": municipality.id})
    assert res.status_code == 200
    ids = [w["id"] for w in res.data["results"]]
    assert ward.id in ids
    assert second_ward.id not in ids
