import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_cannot_access_another_citizens_complaint(
    auth_client, other_citizen, complaint
):
    client = auth_client(other_citizen)
    res = client.get(reverse("complaints-detail", args=[complaint.id]))
    assert res.status_code == 404


@pytest.mark.django_db
def test_dept_admin_cannot_access_other_department_complaint(
    auth_client, other_dept_admin, complaint
):
    client = auth_client(other_dept_admin)
    res = client.get(reverse("complaints-detail", args=[complaint.id]))
    assert res.status_code == 404


@pytest.mark.django_db
def test_unauthenticated_user_cannot_access_complaints(api_client):
    res = api_client.get(reverse("complaints-list"))
    assert res.status_code == 401
