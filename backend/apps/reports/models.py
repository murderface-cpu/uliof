"""FieldReport, ImpactMetric, DonorReport models."""
from django.conf import settings
from django.db import models

from core.models import SoftDeleteModel, TimestampedModel


class FieldReport(TimestampedModel, SoftDeleteModel):
    STATUS = [("draft", "Draft"), ("submitted", "Submitted"), ("approved", "Approved")]

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="field_reports"
    )
    settlement_zone = models.CharField(max_length=32, blank=True)
    report_date = models.DateField()
    households_reached = models.PositiveIntegerField(default=0)
    women_engaged = models.PositiveIntegerField(default=0)
    incidents_documented = models.PositiveIntegerField(default=0)
    services_provided = models.JSONField(default=list, blank=True)
    challenges = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="submitted")

    class Meta:
        ordering = ["-report_date", "-created_at"]
        indexes = [
            models.Index(fields=["settlement_zone", "-report_date"]),
        ]

    def __str__(self):
        return f"FieldReport {self.report_date} {self.settlement_zone}"


class ImpactMetric(TimestampedModel):
    metric_name = models.CharField(max_length=120, db_index=True)
    value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    period_start = models.DateField()
    period_end = models.DateField()
    settlement_zone = models.CharField(max_length=32, blank=True)
    source = models.CharField(max_length=120, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-period_end"]
        indexes = [models.Index(fields=["metric_name", "settlement_zone", "period_end"])]

    def __str__(self):
        return f"{self.metric_name}={self.value} ({self.period_start}–{self.period_end})"


class DonorReport(TimestampedModel):
    title = models.CharField(max_length=200)
    period_start = models.DateField()
    period_end = models.DateField()
    narrative = models.TextField()
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    pdf_file = models.FileField(upload_to="donor_reports/", null=True, blank=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-period_end"]

    def __str__(self):
        return self.title
