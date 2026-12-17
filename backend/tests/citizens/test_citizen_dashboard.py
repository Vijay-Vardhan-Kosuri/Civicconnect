import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_dashboard_returns_metrics_and_recent(auth_client, citizen, complaint):
    client = auth_client(citizen)
    res = client.get(reverse("citizen-dashboard"))
    assert res.status_code == 200
    assert res.data["stats"]["total_complaints"] == 1
    assert res.data["stats"]["pending_complaints"] == 1
    assert len(res.data["recent_complaints"]) == 1
