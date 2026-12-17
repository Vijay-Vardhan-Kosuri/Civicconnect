import pytest
from django.urls import reverse
from apps.notifications.models import Notification, NotificationEventType


@pytest.mark.django_db
def test_assigning_officer_sends_notification(
    auth_client, dept_admin, complaint, department, field_officer
):
    client = auth_client(dept_admin)
    client.post(
        reverse("assignments-list"),
        {"complaint": complaint.id, "department": department.id, "field_officer": field_officer.id},
        format="json",
    )
    assert Notification.objects.filter(
        recipient=field_officer,
        complaint=complaint,
        event_type=NotificationEventType.COMPLAINT_ASSIGNED,
    ).exists()
