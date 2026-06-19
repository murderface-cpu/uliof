"""Events admin."""
from django.contrib import admin
from .models import Event, EventRegistration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "event_type", "start_datetime", "settlement_zone", "capacity", "is_published")
    list_filter = ("event_type", "settlement_zone", "is_published", "is_online")
    search_fields = ("title", "title_sw", "description", "location")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "start_datetime"


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "email", "attended", "cancelled", "created_at")
    list_filter = ("attended", "cancelled")
    search_fields = ("name", "email", "phone", "event__title")
