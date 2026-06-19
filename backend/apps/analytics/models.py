"""Page view + event tracking models."""
from django.db import models

from core.models import TimestampedModel


class PageView(TimestampedModel):
    path = models.CharField(max_length=300, db_index=True)
    user_email = models.CharField(max_length=240, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    referrer = models.CharField(max_length=512, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["path", "-created_at"])]


class Event(TimestampedModel):
    """Generic platform event (button click, form submit, etc.)."""

    name = models.CharField(max_length=120, db_index=True)
    user_email = models.CharField(max_length=240, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["name", "-created_at"])]
