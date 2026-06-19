"""Notification model."""
from django.conf import settings
from django.db import models

from core.models import TimestampedModel


class Notification(TimestampedModel):
    KIND = [("email", "Email"), ("sms", "SMS"), ("in_app", "In-App")]
    STATUS = [("pending", "Pending"), ("sent", "Sent"), ("failed", "Failed")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    kind = models.CharField(max_length=10, choices=KIND, default="in_app")
    subject = models.CharField(max_length=240, blank=True)
    body = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    metadata = models.JSONField(default=dict, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "read_at", "-created_at"])]

    def __str__(self):
        return f"[{self.kind}] {self.user_id} — {self.subject[:50]}"
