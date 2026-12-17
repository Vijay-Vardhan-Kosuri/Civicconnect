import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_notification_preferences_persisted(auth_client, citizen):
    client = auth_client(citizen)
    url = reverse("citizen-profile")
    res = client.patch(url, {"sms_notifications": True, "email_notifications": False}, format="json")
    assert res.status_code == 200
    assert res.data["sms_notifications"] is True
    assert res.data["email_notifications"] is False
