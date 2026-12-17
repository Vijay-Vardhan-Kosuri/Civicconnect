import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintPriority, ComplaintStatus


@pytest.mark.django_db
def test_filter_complaints_by_priority_and_status(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    res = client.get(
        reverse("complaints-list"),
        {"priority": ComplaintPriority.HIGH, "status": ComplaintStatus.SUBMITTED},
    )
    assert res.status_code == 200
    assert res.data["count"] == 1
    res_empty = client.get(
        reverse("complaints-list"), {"priority": ComplaintPriority.LOW}
    )
    assert res_empty.data["count"] == 0
