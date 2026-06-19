"""API v1 URL aggregation."""
from django.urls import include, path

urlpatterns = [
    path("auth/", include("apps.accounts.urls_auth")),
    path("", include("apps.accounts.urls_users")),
    path("", include("apps.cases.urls")),
    path("", include("apps.resources.urls")),
    path("", include("apps.events.urls")),
    path("", include("apps.reports.urls")),
    path("", include("apps.referrals.urls")),
    path("", include("apps.cms.urls")),
    path("", include("apps.notifications.urls")),
    path("", include("apps.analytics.urls")),
]
