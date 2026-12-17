import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_super_admin_can_create_sla_policy(auth_client, super_admin, category):
    client = auth_client(super_admin)
    res = client.post(
        reverse("sla-policies-list"),
        {
            "name": "Road Critical SLA",
            "category": category.id,
            "priority": "CRITICAL",
            "target_hours": 12,
            "target_type": "CALENDAR_HOURS",
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["target_hours"] == 12


@pytest.mark.django_db
def test_dept_admin_cannot_modify_sla_policy(auth_client, dept_admin):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("sla-policies-list"),
        {"name": "Hack SLA", "priority": "HIGH", "target_hours": 999},
        format="json",
    )
    assert res.status_code == 403
