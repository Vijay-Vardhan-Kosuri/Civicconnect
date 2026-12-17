from datetime import timedelta
import pytest
from django.urls import reverse
from django.utils import timezone
from apps.complaints.models import ComplaintStatus
from apps.notifications.models import Notification, NotificationEventType


@pytest.mark.django_db
def test_run_sla_check_endpoint_escalates_and_notifies(
    auth_client, municipal_admin, dept_admin, complaint
):
    complaint.expected_resolution_at = timezone.now() - timedelta(hours=5)
    complaint.save(update_fields=["expected_resolution_at"])
    client = auth_client(municipal_admin)
    res = client.post(reverse("run-sla-check"))
    assert res.status_code == 200
    assert res.data["escalated_count"] == 1
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.ESCALATED
    assert Notification.objects.filter(
        recipient=dept_admin, event_type=NotificationEventType.COMPLAINT_ESCALATED
    ).exists()
