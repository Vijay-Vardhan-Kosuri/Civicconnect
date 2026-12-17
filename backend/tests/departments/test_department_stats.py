import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_department_stats_include_complaint_counts(auth_client, super_admin, department, complaint):
    client = auth_client(super_admin)
    res = client.get(reverse("departments-detail", args=[department.id]))
    assert res.status_code == 200
    assert res.data["total_complaints"] == 1
    assert res.data["open_complaints"] == 1
