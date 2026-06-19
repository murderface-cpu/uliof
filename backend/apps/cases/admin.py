"""Case admin."""
from django.contrib import admin

from .models import (
    Case,
    CaseDocument,
    CaseReferral,
    CaseSafety,
    CaseType,
    CaseUpdate,
)


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ("case_number", "type", "severity", "status", "settlement_zone",
                    "is_anonymous", "assigned_officer", "created_at")
    list_filter = ("status", "type", "severity", "settlement_zone", "is_anonymous")
    search_fields = ("case_number", "title", "description", "location_detail")
    autocomplete_fields = ("survivor", "assigned_officer")
    readonly_fields = ("case_number", "created_at", "updated_at", "closed_at", "tracking_token_hash")
    date_hierarchy = "created_at"


@admin.register(CaseType)
class CaseTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class CaseUpdateInline(admin.TabularInline):
    model = CaseUpdate
    extra = 0
    readonly_fields = ("created_at", "author")


@admin.register(CaseUpdate)
class CaseUpdateAdmin(admin.ModelAdmin):
    list_display = ("case", "update_type", "author", "created_at")
    list_filter = ("update_type",)


@admin.register(CaseDocument)
class CaseDocumentAdmin(admin.ModelAdmin):
    list_display = ("case", "document_type", "original_filename", "size_bytes", "uploaded_by", "created_at")
    search_fields = ("case__case_number", "original_filename")


@admin.register(CaseSafety)
class CaseSafetyAdmin(admin.ModelAdmin):
    list_display = ("case", "immediate_danger", "shelter_needed", "medical_needed", "legal_aid_needed")


@admin.register(CaseReferral)
class CaseReferralAdmin(admin.ModelAdmin):
    list_display = ("case", "referred_to", "status", "referral_type", "created_at")
    list_filter = ("status", "referral_type")
