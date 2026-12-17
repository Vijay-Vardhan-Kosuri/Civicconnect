import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_user_can_update_notification_preferences(auth_client, citizen):
    client = auth_client(citizen)
    url = reverse("notification-preferences")
    res = client.patch(url, {"email_enabled": False, "escalation_alerts": False}, format="json")
    assert res.status_code == 200
    assert res.data["email_enabled"] is False
    assert res.data["escalation_alerts"] is False
