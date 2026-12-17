"""Abstract base models and system settings for CivicConnect."""

from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Abstract base model providing created_at and updated_at timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteQuerySet(models.QuerySet):
    """QuerySet that supports soft-deletion filtering."""

    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)


class SoftDeleteManager(models.Manager):
    """Default manager returning only non-deleted records."""

    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).alive()


class SoftDeleteModel(TimeStampedModel):
    """Abstract base model supporting soft deletion."""

    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])

    def restore(self):
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])


class SystemSetting(TimeStampedModel):
    """Dynamic application settings configurable by Super Admin."""

    CATEGORY_CHOICES = [
        ("GENERAL", "General"),
        ("SLA", "SLA"),
        ("NOTIFICATIONS", "Notifications"),
        ("SECURITY", "Security"),
        ("UPLOADS", "Uploads"),
    ]

    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="GENERAL")
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)

    class Meta:
        db_table = "cc_system_settings"
        ordering = ["category", "key"]

    def __str__(self):
        return f"{self.key} ({self.category})"
