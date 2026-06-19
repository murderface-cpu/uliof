"""CMS admin."""
from django.contrib import admin
from .models import Announcement, Hero, Page


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "is_published", "show_in_footer", "updated_at")
    list_filter = ("is_published", "show_in_footer")
    search_fields = ("title", "body")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Hero)
class HeroAdmin(admin.ModelAdmin):
    list_display = ("headline", "is_active", "created_at")
    list_filter = ("is_active",)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "is_active", "starts_at", "ends_at")
    list_filter = ("kind", "is_active")
