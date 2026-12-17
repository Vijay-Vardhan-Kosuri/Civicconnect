import pytest
from django.urls import reverse
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification


@pytest.mark.django_db
def test_mark_all_notifications_read(auth_client, citizen, complaint):
    for i in range(3):
        send_notification(
            recipient=citizen,
            complaint=complaint,
            event_type=NotificationEventType.STATUS_UPDATED,
            title=f"Update {i}",
            message="Msg",
        )
    client = auth_client(citizen)
    res = client.post(reverse("notifications-mark-all-read"))
    assert res.status_code == 200
    assert res.data["marked_read"] == 3
