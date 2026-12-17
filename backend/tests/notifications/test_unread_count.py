import pytest
from django.urls import reverse
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification


@pytest.mark.django_db
def test_unread_count_decrements_after_read(auth_client, citizen, complaint):
    n = send_notification(
        recipient=citizen,
        complaint=complaint,
        event_type=NotificationEventType.COMPLAINT_VERIFIED,
        title="Verified",
        message="Verified",
    )
    client = auth_client(citizen)
    res1 = client.get(reverse("notifications-unread-count"))
    assert res1.data["unread_count"] == 1
    client.patch(reverse("notifications-read", args=[n.id]))
    res2 = client.get(reverse("notifications-unread-count"))
    assert res2.data["unread_count"] == 0
