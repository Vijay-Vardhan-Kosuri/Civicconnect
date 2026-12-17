import pytest
from django.urls import reverse
from apps.assignments.models import ComplaintAssignment


@pytest.mark.django_db
def test_reassignment_marks_previous_assignment_reassigned(
    auth_client, dept_admin, complaint, department, field_officer, other_officer
):
    client = auth_client(dept_admin)
    client.post(reverse("complaints-verify", args=[complaint.id]), {}, format="json")
    client.post(
        reverse("assignments-list"),
        {"complaint": complaint.id, "department": department.id, "field_officer": field_officer.id},
        format="json",
    )
    res = client.post(
        reverse("assignments-list"),
        {"complaint": complaint.id, "department": department.id, "field_officer": other_officer.id},
        format="json",
    )
    assert res.status_code == 201
    assert ComplaintAssignment.objects.filter(complaint=complaint, status="REASSIGNED").count() == 1
    assert ComplaintAssignment.objects.filter(complaint=complaint, status="ACTIVE").count() == 1
