"""Resource views."""
from django.db.models import F
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.permissions import IsContentManagerOrAbove
from .models import Resource, ResourceCategory
from .serializers import ResourceCategorySerializer, ResourceSerializer


class ResourceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ResourceCategory.objects.all()
    serializer_class = ResourceCategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None
    lookup_field = "slug"


class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"
    search_fields = ["title", "title_sw", "summary", "body"]
    filterset_fields = ["category", "language", "is_published"]
    ordering_fields = ["created_at", "view_count", "title"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = Resource.objects.select_related("category", "author").prefetch_related("tags")
        # public lists show only published; staff see all
        if not (self.request.user.is_authenticated and self.request.user.role in {"superadmin", "content_manager"}):
            qs = qs.filter(is_published=True)
        return qs.filter(is_deleted=False)

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsContentManagerOrAbove()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["get"], url_path="featured")
    def featured(self, request):
        qs = self.get_queryset().filter(is_published=True).order_by("-view_count", "-created_at")[:6]
        ser = self.get_serializer(qs, many=True)
        return Response({"status": "success", "data": ser.data})

    @action(detail=True, methods=["post"], url_path="view", permission_classes=[AllowAny])
    def increment_view(self, request, slug=None):
        # Atomic counter
        Resource.objects.filter(pk=self.get_object().pk).update(view_count=F("view_count") + 1)
        return Response({"status": "success", "data": {"ok": True}})
