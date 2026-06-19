"""Resources admin."""
from django.contrib import admin

from .models import Resource, ResourceCategory, ResourceTag


@admin.register(ResourceCategory)
class ResourceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ResourceTag)
class ResourceTagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "language", "view_count", "author", "created_at")
    list_filter = ("is_published", "language", "category")
    search_fields = ("title", "title_sw", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("author",)
    readonly_fields = ("view_count", "created_at", "updated_at")
