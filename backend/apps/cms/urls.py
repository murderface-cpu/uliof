"""CMS URLs."""
from rest_framework.routers import DefaultRouter
from .views import AnnouncementViewSet, HeroViewSet, PageViewSet

router = DefaultRouter()
router.register("cms/pages", PageViewSet, basename="page")
router.register("cms/hero", HeroViewSet, basename="hero")
router.register("cms/announcements", AnnouncementViewSet, basename="announcement")

urlpatterns = router.urls
