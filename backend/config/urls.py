"""URL Configuration - aggregates per-app routes."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.decorators.csrf import csrf_exempt
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.auth_views import LoginView, MFALoginView, LogoutView, RegisterView
from core.views import HealthView, LandingView

api_v1_patterns = [
    path("auth/", include("apps.accounts.urls_auth")),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("users/", include("apps.accounts.urls_users")),
    path("", include("apps.cases.urls")),
    path("", include("apps.resources.urls")),
    path("", include("apps.events.urls")),
    path("", include("apps.reports.urls")),
    path("", include("apps.referrals.urls")),
    path("", include("apps.cms.urls")),
    path("", include("apps.notifications.urls")),
    path("", include("apps.analytics.urls")),
]

urlpatterns = [
    path("", LandingView.as_view(), name="landing"),
    path("admin/", admin.site.urls),
    path("api/v1/", include((api_v1_patterns, "v1"))),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    path("health/", HealthView.as_view(), name="health"),
    path("silk/", include("silk.urls", namespace="silk")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    import debug_toolbar
    urlpatterns += [path("__debug__/", include(debug_toolbar.urls))]
