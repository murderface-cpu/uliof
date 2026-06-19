"""Event + EventRegistration models."""
from django.conf import settings
from django.db import models
from django.utils.text import slugify

from core.models import SoftDeleteModel, TimestampedModel


class Event(TimestampedModel, SoftDeleteModel):
    EVENT_TYPES = [
        ("training", "Training"),
        ("legal_clinic", "Legal Clinic"),
        ("community_meeting", "Community Meeting"),
        ("webinar", "Webinar"),
        ("outreach", "Outreach"),
    ]

    title = models.CharField(max_length=200)
    title_sw = models.CharField(max_length=200, blank=True)
    slug = models.SlugField(unique=True, max_length=240)
    description = models.TextField()
    event_type = models.CharField(max_length=24, choices=EVENT_TYPES, default="community_meeting")
    location = models.CharField(max_length=240)
    settlement_zone = models.CharField(max_length=32, blank=True)
    start_datetime = models.DateTimeField(db_index=True)
    end_datetime = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=50)
    is_online = models.BooleanField(default=False)
    meeting_link = models.URLField(blank=True)
    organiser_name = models.CharField(max_length=200, blank=True)
    organiser_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    image = models.ImageField(upload_to="events/", null=True, blank=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_datetime"]
        indexes = [models.Index(fields=["start_datetime", "is_published"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:240]
        super().save(*args, **kwargs)

    @property
    def is_upcoming(self) -> bool:
        from django.utils import timezone
        return self.start_datetime > timezone.now()

    @property
    def seats_taken(self) -> int:
        return self.registrations.filter(cancelled=False).count()

    @property
    def seats_remaining(self) -> int:
        return max(0, self.capacity - self.seats_taken)


class EventRegistration(TimestampedModel):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField(max_length=160)
    phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    attended = models.BooleanField(default=False)
    cancelled = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("event", "email")]

    def __str__(self):
        return f"{self.name} → {self.event.title}"
