"""Municipal department models for CivicConnect."""

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel
from apps.locations.models import Municipality


class Department(SoftDeleteModel):
    """Municipal department responsible for specific civic service domains."""

    municipality = models.ForeignKey(
        Municipality, on_delete=models.CASCADE, related_name="departments"
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30, db_index=True)
    description = models.TextField(blank=True)
    head_admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="headed_departments",
    )
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=25, blank=True)
    office_address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "cc_departments"
        unique_together = [("municipality", "code")]
        indexes = [
            models.Index(fields=["municipality", "is_active"]),
        ]
        ordering = ["municipality__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.code} - {self.municipality.code})"
