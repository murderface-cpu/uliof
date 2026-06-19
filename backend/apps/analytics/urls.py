"""Analytics URLs."""
from django.urls import path
from .views import KPIView, TrackView

urlpatterns = [
    path("analytics/track/", TrackView.as_view(), name="analytics-track"),
    path("analytics/kpi/", KPIView.as_view(), name="analytics-kpi"),
]
