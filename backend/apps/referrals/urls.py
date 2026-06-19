"""Referrals URLs."""
from rest_framework.routers import DefaultRouter
from .views import OrganisationViewSet, ReferralRequestViewSet, ServiceViewSet

router = DefaultRouter()
router.register("referrals/organisations", OrganisationViewSet, basename="organisation")
router.register("referrals/services", ServiceViewSet, basename="service")
router.register("referrals/request", ReferralRequestViewSet, basename="referral-request")

urlpatterns = router.urls
