"""Cross-app views (health check, landing)."""
from django.http import JsonResponse
from django.views import View
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import connection
from django.core.cache import cache


class HealthView(View):
    """Liveness + readiness check used by docker / k8s."""

    def get(self, request):
        checks = {"db": "ok", "cache": "ok"}
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception as exc:  # noqa
            checks["db"] = f"error: {exc}"
        try:
            cache.set("health", "ok", 5)
            cache.get("health")
        except Exception as exc:  # noqa
            checks["cache"] = f"error: {exc}"

        healthy = all(v == "ok" for v in checks.values())
        return JsonResponse(
            {"status": "healthy" if healthy else "degraded", "checks": checks},
            status=200 if healthy else 503,
        )


class LandingView(APIView):
    """Tiny landing at /, useful for hitting the API root via curl/browser."""

    permission_classes = []
    authentication_classes = []

    def get(self, request):
        return Response(
            {
                "status": "success",
                "data": {
                    "name": "Haki Yetu API",
                    "version": "1.0.0",
                    "tagline": "Our Rights. Women's Rights in Nakuru Informal Settlements.",
                    "docs": "/api/docs/",
                    "schema": "/api/schema/",
                    "health": "/health/",
                    "endpoints": {
                        "auth": "/api/v1/auth/",
                        "cases": "/api/v1/cases/",
                        "resources": "/api/v1/resources/",
                        "events": "/api/v1/events/",
                        "reports": "/api/v1/reports/",
                        "referrals": "/api/v1/referrals/",
                    },
                },
            },
            status=status.HTTP_200_OK,
        )
