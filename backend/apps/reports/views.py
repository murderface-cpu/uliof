"""Reports views + aggregations."""
from datetime import date, datetime, timedelta

from django.db.models import Count, Q, Sum
from django.utils.dateparse import parse_date
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.cases.models import Case
from core.permissions import (
    IsCaseOfficerOrAbove,
    IsDonorOrAbove,
    IsFieldOfficerOrAbove,
)
from .models import DonorReport, FieldReport, ImpactMetric
from .serializers import DonorReportSerializer, FieldReportSerializer, ImpactMetricSerializer


class FieldReportViewSet(viewsets.ModelViewSet):
    serializer_class = FieldReportSerializer
    permission_classes = [IsAuthenticated, IsFieldOfficerOrAbove]
    filterset_fields = ["settlement_zone", "status", "report_date"]
    ordering_fields = ["report_date", "created_at"]
    search_fields = ["challenges", "recommendations"]

    def get_queryset(self):
        qs = FieldReport.objects.select_related("submitted_by").filter(is_deleted=False)
        u = self.request.user
        if u.role == "superadmin":
            return qs
        return qs.filter(
            Q(submitted_by=u) | Q(settlement_zone=u.settlement_zone)
        )

    def perform_create(self, serializer):
        serializer.save(submitted_by=self.request.user)


class ImpactMetricViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ImpactMetricSerializer
    permission_classes = [IsAuthenticated, IsDonorOrAbove]
    filterset_fields = ["metric_name", "settlement_zone"]
    ordering_fields = ["period_end", "metric_name"]

    def get_queryset(self):
        return ImpactMetric.objects.all()

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        """Aggregate high-level KPIs across the last 12 months."""
        cutoff = date.today() - timedelta(days=365)
        cases = Case.objects.filter(is_deleted=False, created_at__date__gte=cutoff)
        women_reached = cases.values("survivor").distinct().count()
        active_cases = cases.exclude(status__in=["resolved", "closed"]).count()
        closed_cases = cases.filter(status__in=["resolved", "closed"]).count()
        referred = cases.filter(status="referred").count()
        by_type = list(cases.values("type").annotate(count=Count("id")).order_by("-count"))
        by_zone = list(cases.values("settlement_zone").annotate(count=Count("id")).order_by("-count"))
        by_month = []
        for i in range(11, -1, -1):
            d = date.today().replace(day=1) - timedelta(days=30 * i)
            month_start = d.replace(day=1)
            next_month = (month_start + timedelta(days=32)).replace(day=1)
            by_month.append({
                "month": month_start.strftime("%Y-%m"),
                "label": month_start.strftime("%b %Y"),
                "count": cases.filter(created_at__date__gte=month_start, created_at__date__lt=next_month).count(),
            })

        return Response({
            "status": "success",
            "data": {
                "period_start": cutoff.isoformat(),
                "period_end": date.today().isoformat(),
                "women_reached": women_reached,
                "active_cases": active_cases,
                "closed_cases": closed_cases,
                "referred": referred,
                "by_type": by_type,
                "by_zone": by_zone,
                "by_month": by_month,
            },
        })

    @action(detail=False, methods=["get"], url_path="by-settlement")
    def by_settlement(self, request):
        qs = (
            Case.objects.filter(is_deleted=False)
            .values("settlement_zone")
            .annotate(
                total=Count("id"),
                active=Count("id", filter=Q(status__in=["intake", "assessment", "active", "referred", "escalated"])),
                closed=Count("id", filter=Q(status__in=["resolved", "closed"])),
            )
            .order_by("settlement_zone")
        )
        return Response({"status": "success", "data": list(qs)})


class DonorReportViewSet(viewsets.ModelViewSet):
    serializer_class = DonorReportSerializer
    permission_classes = [IsAuthenticated, IsDonorOrAbove]
    filterset_fields = ["is_published", "period_start", "period_end"]
    ordering_fields = ["period_end", "created_at"]
    search_fields = ["title", "narrative"]

    def get_queryset(self):
        qs = DonorReport.objects.all()
        if not (self.request.user.role in {"superadmin"}):
            qs = qs.filter(is_published=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)

    @action(detail=False, methods=["post"], url_path="generate")
    def generate(self, request):
        """Kick off async generation of a donor report PDF."""
        from .tasks import generate_donor_report
        title = request.data.get("title", "Programme Impact Report")
        period_start = parse_date(request.data.get("period_start", "")) or (date.today() - timedelta(days=90))
        period_end = parse_date(request.data.get("period_end", "")) or date.today()
        narrative = request.data.get("narrative", "")
        report = DonorReport.objects.create(
            title=title, period_start=period_start, period_end=period_end,
            narrative=narrative, generated_by=request.user,
        )
        generate_donor_report.delay(report.id)
        return Response(
            {"status": "success", "data": DonorReportSerializer(report, context={"request": request}).data},
            status=status.HTTP_202_ACCEPTED,
        )
