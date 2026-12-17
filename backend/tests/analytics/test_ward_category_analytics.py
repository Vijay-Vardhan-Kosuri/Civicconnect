import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_ward_and_category_analytics_endpoints(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    ward_res = client.get(reverse("analytics-wards"))
    cat_res = client.get(reverse("analytics-categories"))
    trend_res = client.get(reverse("analytics-trends"))
    assert ward_res.status_code == 200
    assert cat_res.status_code == 200
    assert trend_res.status_code == 200
    assert ward_res.data[0]["total"] == 1
    assert cat_res.data[0]["total"] == 1
