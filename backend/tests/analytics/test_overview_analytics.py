import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_analytics_overview_reflects_database_counts(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    res = client.get(reverse("analytics-overview"))
    assert res.status_code == 200
    assert res.data["total_complaints"] == 1
    assert res.data["pending_complaints"] == 1
