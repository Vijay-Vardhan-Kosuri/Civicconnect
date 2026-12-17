import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_department_admin_can_verify_complaint(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("complaints-verify", args=[complaint.id]),
        {"notes": "Verified location and severity."},
        format="json",
    )
    assert res.status_code == 200
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.VERIFIED
    assert complaint.verified_by == dept_admin
