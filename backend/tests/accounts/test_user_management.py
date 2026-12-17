import pytest
from django.urls import reverse
from apps.accounts.models import RoleCode


@pytest.mark.django_db
def test_municipal_admin_can_create_field_officer(
    auth_client, municipal_admin, roles, municipality, department
):
    client = auth_client(municipal_admin)
    res = client.post(
        reverse("users-list"),
        {
            "full_name": "New Officer",
            "email": "newofficer@civic.gov",
            "password": "OfficerPassword@2026",
            "role": roles[RoleCode.FIELD_OFFICER].id,
            "municipality": municipality.id,
            "department": department.id,
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["role_code"] == RoleCode.FIELD_OFFICER


@pytest.mark.django_db
def test_super_admin_can_deactivate_user(auth_client, super_admin, field_officer):
    client = auth_client(super_admin)
    res = client.post(reverse("users-deactivate", args=[field_officer.id]))
    assert res.status_code == 200
    field_officer.refresh_from_db()
    assert field_officer.is_active is False


@pytest.mark.django_db
def test_citizen_cannot_create_staff_user(auth_client, citizen, roles):
    client = auth_client(citizen)
    res = client.post(
        reverse("users-list"),
        {
            "full_name": "Hacker",
            "email": "hacker@civic.gov",
            "password": "OfficerPassword@2026",
            "role": roles[RoleCode.SUPER_ADMIN].id,
        },
        format="json",
    )
    assert res.status_code == 403
