import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_department_analytics_blocked_for_citizen(auth_client, citizen):
    client = auth_client(citizen)
    res = client.get(reverse("analytics-departments"))
    assert res.status_code == 403


@pytest.mark.django_db
def test_department_analytics_returns_breakdown(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    res = client.get(reverse("analytics-departments"))
    assert res.status_code == 200
    assert len(res.data) == 1
    assert res.data[0]["total"] == 1
