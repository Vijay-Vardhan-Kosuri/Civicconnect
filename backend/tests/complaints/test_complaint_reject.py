import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_department_admin_can_reject_with_reason(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("complaints-reject", args=[complaint.id]),
        {"reason": "Duplicate of existing work order."},
        format="json",
    )
    assert res.status_code == 200
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.REJECTED


@pytest.mark.django_db
def test_reject_requires_reason(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    res = client.post(reverse("complaints-reject", args=[complaint.id]), {}, format="json")
    assert res.status_code == 400
