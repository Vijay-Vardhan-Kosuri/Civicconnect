from rest_framework import serializers
from .models import Notification, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    complaint_reference = serializers.CharField(
        source="complaint.reference_number", read_only=True
    )

    class Meta:
        model = Notification
        fields = [
            "id",
            "complaint",
            "complaint_reference",
            "event_type",
            "channel",
            "title",
            "message",
            "is_read",
            "read_at",
            "delivery_status",
            "delivery_detail",
            "created_at",
        ]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            "in_app_enabled",
            "email_enabled",
            "sms_enabled",
            "escalation_alerts",
            "assignment_alerts",
            "status_update_alerts",
        ]
