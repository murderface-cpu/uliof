"""Analytics admin."""
from django.contrib import admin
from .models import Event, PageView


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ("path", "user_email", "ip_address", "created_at")
    list_filter = ("path",)
    search_fields = ("path", "user_email", "ip_address")
    date_hierarchy = "created_at"


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("name", "user_email", "created_at")
    list_filter = ("name",)
    search_fields = ("name", "user_email")
    date_hierarchy = "created_at"
