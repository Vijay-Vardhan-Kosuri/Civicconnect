import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_super_admin_can_list_roles(auth_client, super_admin, roles):
    client = auth_client(super_admin)
    res = client.get(reverse("roles-list"))
    assert res.status_code == 200
    assert len(res.data["results"]) >= 6


@pytest.mark.django_db
def test_municipal_admin_cannot_access_role_management(auth_client, municipal_admin):
    client = auth_client(municipal_admin)
    res = client.get(reverse("roles-list"))
    assert res.status_code == 403


@pytest.mark.django_db
def test_citizen_cannot_access_role_management(auth_client, citizen):
    client = auth_client(citizen)
    res = client.get(reverse("roles-list"))
    assert res.status_code == 403
