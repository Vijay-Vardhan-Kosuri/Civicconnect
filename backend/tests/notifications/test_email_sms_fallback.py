import pytest
from apps.notifications.models import Notification, NotificationEventType
from apps.notifications.services import send_notification


@pytest.mark.django_db
def test_sms_without_provider_records_skipped_unconfigured(citizen, complaint, settings):
    settings.SMS_PROVIDER_ENABLED = False
    pref = citizen.notification_preference
    pref.sms_enabled = True
    pref.save(update_fields=["sms_enabled"])
    citizen.phone_number = "+919876543210"
    citizen.save(update_fields=["phone_number"])

    send_notification(
        recipient=citizen,
        complaint=complaint,
        event_type=NotificationEventType.STATUS_UPDATED,
        title="SMS Test",
        message="Testing SMS unconfigured",
    )
    sms_log = Notification.objects.get(recipient=citizen, channel="SMS")
    assert sms_log.delivery_status == "SKIPPED_UNCONFIGURED"
