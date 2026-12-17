import pytest
from django.urls import reverse
from apps.notifications.models import NotificationEventType
from apps.notifications.services import send_notification


@pytest.mark.django_db
def test_user_receives_only_own_in_app_notifications(auth_client, citizen, other_citizen, complaint):
    send_notification(
        recipient=citizen,
        complaint=complaint,
        event_type=NotificationEventType.COMPLAINT_SUBMITTED,
        title="Registered",
        message="Your complaint was registered.",
    )
    client = auth_client(citizen)
    res = client.get(reverse("notifications-list"))
    assert res.status_code == 200
    assert res.data["count"] == 1

    other_res = auth_client(other_citizen).get(reverse("notifications-list"))
    assert other_res.data["count"] == 0
