"""Notifications admin."""
from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "kind", "subject", "status", "read_at", "created_at")
    list_filter = ("kind", "status")
    search_fields = ("user__email", "subject", "body")
    readonly_fields = ("created_at", "updated_at")
