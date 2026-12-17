import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_admin_can_create_complaint_category(auth_client, municipal_admin, department):
    client = auth_client(municipal_admin)
    res = client.post(
        reverse("complaint-categories-list"),
        {
            "name": "Illegal Dumping",
            "code": "ILLEGAL_DUMPING",
            "default_department": department.id,
        },
        format="json",
    )
    assert res.status_code == 201


@pytest.mark.django_db
def test_citizen_cannot_create_complaint_category(auth_client, citizen):
    client = auth_client(citizen)
    res = client.post(
        reverse("complaint-categories-list"),
        {"name": "Illegal Dumping", "code": "ILLEGAL_DUMPING"},
        format="json",
    )
    assert res.status_code == 403
