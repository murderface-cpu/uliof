"""Notification serializers + helper functions."""
from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "user", "kind", "subject", "body", "status", "metadata",
                  "read_at", "created_at"]
        read_only_fields = fields
