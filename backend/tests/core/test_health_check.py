import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_health_check_endpoint(api_client):
    res = api_client.get(reverse("health-check"))
    assert res.status_code == 200
    assert res.data["status"] == "healthy"
    assert res.data["database"] == "connected"
