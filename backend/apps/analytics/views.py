"""Analytics views — lightweight page-view + event ingestion + KPI rollup."""
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cases.models import Case
from apps.events.models import Event as PlatformEvent
from apps.resources.models import Resource
from core.permissions import IsDonorOrAbove
from .models import Event, PageView


class TrackView(APIView):
    """Ingest a page-view or custom event. Public, throttled."""
    permission_classes = [AllowAny]
    throttle_scope = "intake"

    def post(self, request):
        kind = request.data.get("kind", "page_view")
        ip = request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", "")).split(",")[0].strip()
        ua = request.META.get("HTTP_USER_AGENT", "")[:512]
        user_email = ""
        if request.user.is_authenticated:
            user_email = request.user.email
        if kind == "page_view":
            PageView.objects.create(
                path=request.data.get("path", "/")[:300],
                user_email=user_email,
                ip_address=ip or None,
                user_agent=ua,
                referrer=request.data.get("referrer", "")[:512],
                metadata=request.data.get("metadata", {}),
            )
        else:
            Event.objects.create(
                name=kind,
                user_email=user_email,
                metadata=request.data.get("metadata", {}),
            )
        return Response({"status": "success", "data": {"ok": True}})


class KPIView(APIView):
    """Public-safe KPI counters for the home page."""
    permission_classes = [AllowAny]

    def get(self, request):
        women_reached = Case.objects.filter(is_deleted=False).values("survivor").distinct().count()
        cases_resolved = Case.objects.filter(is_deleted=False, status__in=["resolved", "closed"]).count()
        settlements = list(
            Case.objects.filter(is_deleted=False)
            .exclude(settlement_zone="")
            .values_list("settlement_zone", flat=True).distinct()
        )
        partners = 12  # static baseline; production: count active organisations
        return Response({
            "status": "success",
            "data": {
                "women_reached": women_reached,
                "cases_resolved": cases_resolved,
                "settlements_covered": len(settlements),
                "settlement_zones": settlements,
                "partner_organisations": partners,
                "resources_published": Resource.objects.filter(is_published=True, is_deleted=False).count(),
            },
        })
