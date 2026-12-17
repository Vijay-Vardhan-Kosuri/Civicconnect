import pytest
from django.urls import reverse
from apps.departments.models import Department


@pytest.mark.django_db
def test_municipal_admin_only_sees_own_municipality_departments(
    auth_client, municipal_admin, department, second_municipality
):
    other_dept = Department.objects.create(
        municipality=second_municipality, name="Other", code="OTH"
    )
    client = auth_client(municipal_admin)
    res = client.get(reverse("departments-list"))
    assert res.status_code == 200
    ids = [d["id"] for d in res.data["results"]]
    assert department.id in ids
    assert other_dept.id not in ids
