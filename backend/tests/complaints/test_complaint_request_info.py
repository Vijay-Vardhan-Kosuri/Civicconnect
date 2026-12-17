import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_dept_admin_can_request_additional_info(auth_client, dept_admin, complaint, citizen):
    client = auth_client(dept_admin)
    res = client.post(
        reverse("complaints-request-info", args=[complaint.id]),
        {"message": "Please share a clearer photo of the street sign."},
        format="json",
    )
    assert res.status_code == 200
    assert Notification.objects.filter(recipient=citizen, complaint=complaint).exists()
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.SUBMITTED or complaint.status == ComplaintStatus.ON_HOLD
