import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_dashboard_only_counts_own_complaints(
    auth_client, citizen, other_citizen, complaint
):
    client = auth_client(other_citizen)
    res = client.get(reverse("citizen-dashboard"))
    assert res.status_code == 200
    assert res.data["stats"]["total_complaints"] == 0
