import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_dept_admin_cannot_create_ward(auth_client, dept_admin, municipality):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("wards-list"),
        {"municipality": municipality.id, "name": "Test", "ward_number": "W-99"},
        format="json",
    )
    assert res.status_code == 403
