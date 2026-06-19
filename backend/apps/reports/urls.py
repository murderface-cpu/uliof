"""Reports URLs."""
from rest_framework.routers import DefaultRouter
from .views import DonorReportViewSet, FieldReportViewSet, ImpactMetricViewSet

router = DefaultRouter()
router.register("reports/field", FieldReportViewSet, basename="field-report")
router.register("reports/impact", ImpactMetricViewSet, basename="impact-metric")
router.register("reports/donor", DonorReportViewSet, basename="donor-report")

urlpatterns = router.urls
