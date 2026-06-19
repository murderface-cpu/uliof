"""Accounts admin."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import AnonymousSession, AuditLog, Role, User, UserProfile


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    ordering = ("email",)
    list_display = ("email", "full_name", "role", "is_active", "mfa_enabled", "settlement_zone", "last_login")
    list_filter = ("role", "is_active", "mfa_enabled", "settlement_zone", "preferred_language")
    search_fields = ("email", "full_name", "phone")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("full_name", "phone", "preferred_language", "settlement_zone")}),
        ("Permissions", {"fields": ("role", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("MFA / Security", {"fields": ("mfa_enabled", "mfa_secret", "mfa_pending", "last_login_ip", "failed_login_count", "locked_until")}),
        ("Privacy", {"fields": ("terms_accepted_at", "privacy_accepted_at", "is_anonymous_reporter")}),
        ("Important dates", {"fields": ("last_login", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "password1", "password2", "role"),
        }),
    )
    readonly_fields = ("created_at", "updated_at", "last_login", "last_login_ip")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "organisation", "title")
    search_fields = ("user__email", "organisation", "title")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "user", "action", "target_model", "target_id", "ip_address")
    list_filter = ("action", "target_model", "timestamp")
    search_fields = ("user__email", "action", "target_model", "target_id", "ip_address")
    readonly_fields = [f.name for f in AuditLog._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False  # append-only

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(AnonymousSession)
class AnonymousSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "is_active", "expires_at", "ip_address", "created_at")
    list_filter = ("is_active",)
    readonly_fields = ("token_hash", "created_at", "updated_at")
