"""Municipality, Zone, and Ward models for CivicConnect."""
from django.db import models
from apps.core.models import SoftDeleteModel


class Municipality(SoftDeleteModel):
    """Represents a municipal corporation or local governing body."""

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=30, unique=True, db_index=True)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default="India")
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=25, blank=True)
    address = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "cc_municipalities"
        verbose_name_plural = "Municipalities"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Zone(SoftDeleteModel):
    """Administrative zone within a municipality."""

    municipality = models.ForeignKey(
        Municipality, on_delete=models.CASCADE, related_name="zones"
    )
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=30)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "cc_zones"
        unique_together = [("municipality", "code")]
        ordering = ["municipality__name", "name"]

    def __str__(self):
        return f"{self.name} - {self.municipality.code}"


class Ward(SoftDeleteModel):
    """Electoral/administrative ward within a municipality and optional zone."""

    municipality = models.ForeignKey(
        Municipality, on_delete=models.CASCADE, related_name="wards"
    )
    zone = models.ForeignKey(
        Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="wards"
    )
    name = models.CharField(max_length=120)
    ward_number = models.CharField(max_length=30)
    postal_code = models.CharField(max_length=20, blank=True)
    population_estimate = models.PositiveIntegerField(null=True, blank=True)
    center_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    center_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "cc_wards"
        unique_together = [("municipality", "ward_number")]
        indexes = [
            models.Index(fields=["municipality", "is_active"]),
        ]
        ordering = ["municipality__name", "ward_number"]

    def __str__(self):
        return f"Ward {self.ward_number}: {self.name} ({self.municipality.code})"
