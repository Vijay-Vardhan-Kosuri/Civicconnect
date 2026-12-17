import pytest
from django.urls import reverse
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification


@pytest.mark.django_db
def test_mark_single_notification_as_read(auth_client, citizen, complaint):
    notif = send_notification(
        recipient=citizen,
        complaint=complaint,
        event_type=NotificationEventType.STATUS_UPDATED,
        title="Update",
        message="Status changed.",
    )
    client = auth_client(citizen)
    res = client.patch(reverse("notifications-read", args=[notif.id]))
    assert res.status_code == 200
    assert res.data["is_read"] is True
    assert res.data["read_at"] is not None
