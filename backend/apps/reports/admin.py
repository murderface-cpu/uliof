"""Reports admin."""
from django.contrib import admin
from .models import DonorReport, FieldReport, ImpactMetric


@admin.register(FieldReport)
class FieldReportAdmin(admin.ModelAdmin):
    list_display = ("report_date", "settlement_zone", "submitted_by", "women_engaged", "households_reached", "status")
    list_filter = ("status", "settlement_zone")
    search_fields = ("settlement_zone", "challenges", "recommendations")
    date_hierarchy = "report_date"


@admin.register(ImpactMetric)
class ImpactMetricAdmin(admin.ModelAdmin):
    list_display = ("metric_name", "value", "period_start", "period_end", "settlement_zone")
    list_filter = ("metric_name", "settlement_zone")


@admin.register(DonorReport)
class DonorReportAdmin(admin.ModelAdmin):
    list_display = ("title", "period_start", "period_end", "is_published", "generated_by")
    list_filter = ("is_published",)
    search_fields = ("title", "narrative")
