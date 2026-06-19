"""Case URL configuration."""
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    AnonymousIntakeView,
    AnonymousTrackView,
    CaseTypeViewSet,
    CaseViewSet,
)

router = DefaultRouter()
router.register("cases/types", CaseTypeViewSet, basename="case-type")
router.register("cases", CaseViewSet, basename="case")

urlpatterns = router.urls + [
    path("cases/anonymous/", AnonymousIntakeView.as_view(), name="case-anonymous-intake"),
    path("cases/anonymous/<str:token>/", AnonymousTrackView.as_view(), name="case-anonymous-track"),
]
