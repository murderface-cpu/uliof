"""Event serializers."""
from rest_framework import serializers

from .models import Event, EventRegistration


class EventSerializer(serializers.ModelSerializer):
    seats_taken = serializers.IntegerField(read_only=True)
    seats_remaining = serializers.IntegerField(read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "title_sw", "slug", "description", "event_type",
            "location", "settlement_zone", "start_datetime", "end_datetime",
            "capacity", "is_online", "meeting_link", "organiser_name", "organiser_user",
            "image", "image_url", "is_published", "is_upcoming",
            "seats_taken", "seats_remaining", "created_at",
        ]
        read_only_fields = ["id", "slug", "seats_taken", "seats_remaining", "is_upcoming", "image_url", "created_at"]

    def get_image_url(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        try:
            url = obj.image.url
            return request.build_absolute_uri(url) if request else url
        except Exception:
            return None


class EventRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventRegistration
        fields = [
            "id", "event", "user", "name", "phone", "email",
            "attended", "cancelled", "notes", "created_at",
        ]
        read_only_fields = ["id", "user", "attended", "cancelled", "created_at"]
