"""Report serializers."""
from rest_framework import serializers

from .models import DonorReport, FieldReport, ImpactMetric


class FieldReportSerializer(serializers.ModelSerializer):
    submitted_by_email = serializers.CharField(source="submitted_by.email", read_only=True, default=None)
    submitted_by_name = serializers.CharField(source="submitted_by.full_name", read_only=True, default=None)

    class Meta:
        model = FieldReport
        fields = [
            "id", "submitted_by", "submitted_by_email", "submitted_by_name",
            "settlement_zone", "report_date", "households_reached", "women_engaged",
            "incidents_documented", "services_provided", "challenges", "recommendations",
            "status", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "submitted_by_email", "submitted_by_name", "created_at", "updated_at"]


class ImpactMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImpactMetric
        fields = [
            "id", "metric_name", "value", "period_start", "period_end",
            "settlement_zone", "source", "metadata", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class DonorReportSerializer(serializers.ModelSerializer):
    pdf_url = serializers.SerializerMethodField()
    generated_by_email = serializers.CharField(source="generated_by.email", read_only=True, default=None)

    class Meta:
        model = DonorReport
        fields = [
            "id", "title", "period_start", "period_end", "narrative",
            "generated_by", "generated_by_email", "pdf_file", "pdf_url",
            "is_published", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "pdf_url", "generated_by_email", "created_at", "updated_at"]

    def get_pdf_url(self, obj):
        if not obj.pdf_file:
            return None
        request = self.context.get("request")
        try:
            url = obj.pdf_file.url
            return request.build_absolute_uri(url) if request else url
        except Exception:
            return None
