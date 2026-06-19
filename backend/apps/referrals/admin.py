"""Referrals admin."""
from django.contrib import admin
from .models import Organisation, ReferralRequest, Service


@admin.register(Organisation)
class OrganisationAdmin(admin.ModelAdmin):
    list_display = ("name", "org_type", "settlement_zone", "phone", "is_24hr", "is_active")
    list_filter = ("org_type", "settlement_zone", "is_24hr", "is_active")
    search_fields = ("name", "address", "phone", "email")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("service_name", "organisation", "is_free", "availability")
    list_filter = ("is_free",)
    search_fields = ("service_name", "description")


@admin.register(ReferralRequest)
class ReferralRequestAdmin(admin.ModelAdmin):
    list_display = ("case", "organisation", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("case__case_number", "organisation__name", "notes")
