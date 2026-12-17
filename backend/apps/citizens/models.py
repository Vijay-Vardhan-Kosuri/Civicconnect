"""Citizen profile extension model for CivicConnect."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class CitizenProfile(TimeStampedModel):
    """Stores citizen-specific residential and preference metadata."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="citizen_profile",
    )
    national_id_last4 = models.CharField(max_length=4, blank=True)
    alternate_phone = models.CharField(max_length=25, blank=True)
    landmark = models.CharField(max_length=200, blank=True)
    pincode = models.CharField(max_length=20, blank=True)
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    in_app_notifications = models.BooleanField(default=True)

    class Meta:
        db_table = "cc_citizen_profiles"

    def __str__(self):
        return f"CitizenProfile({self.user.email})"
