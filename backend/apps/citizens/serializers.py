from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer

from .models import CitizenProfile


class CitizenProfileSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)
    full_name = serializers.CharField(source="user.full_name", required=False)
    phone_number = serializers.CharField(source="user.phone_number", required=False)
    address = serializers.CharField(source="user.address", required=False)
    preferred_contact_method = serializers.CharField(
        source="user.preferred_contact_method", required=False
    )

    class Meta:
        model = CitizenProfile
        fields = [
            "id",
            "user",
            "full_name",
            "phone_number",
            "address",
            "preferred_contact_method",
            "national_id_last4",
            "alternate_phone",
            "landmark",
            "pincode",
            "email_notifications",
            "sms_notifications",
            "in_app_notifications",
            "updated_at",
        ]

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        if user_data:
            for attr, val in user_data.items():
                setattr(instance.user, attr, val)
            instance.user.save()
        return super().update(instance, validated_data)
