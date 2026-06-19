"""Resource URLs."""
from rest_framework.routers import DefaultRouter
from .views import ResourceCategoryViewSet, ResourceViewSet

router = DefaultRouter()
router.register("resources", ResourceViewSet, basename="resource")
router.register("resources-categories", ResourceCategoryViewSet, basename="resource-category")

urlpatterns = router.urls
