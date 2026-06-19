"""CMS views."""
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.permissions import IsContentManagerOrAbove
from .models import Announcement, Hero, Page
from .serializers import AnnouncementSerializer, HeroSerializer, PageSerializer


class PageViewSet(viewsets.ModelViewSet):
    queryset = Page.objects.filter(is_published=True, is_deleted=False)
    serializer_class = PageSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        qs = Page.objects.filter(is_deleted=False)
        if not (self.request.user.is_authenticated and self.request.user.role in {"superadmin", "content_manager"}):
            qs = qs.filter(is_published=True)
        return qs

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsContentManagerOrAbove()]
        return super().get_permissions()


class HeroViewSet(viewsets.ModelViewSet):
    queryset = Hero.objects.all()
    serializer_class = HeroSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        if self.action == "list":
            return Hero.objects.filter(is_active=True)
        return Hero.objects.all()

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsContentManagerOrAbove()]
        return super().get_permissions()

    @action(detail=False, methods=["get"], url_path="active")
    def active(self, request):
        hero = Hero.objects.filter(is_active=True).order_by("-created_at").first()
        if not hero:
            return Response({"status": "success", "data": None})
        return Response({"status": "success", "data": HeroSerializer(hero, context={"request": request}).data})


class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = AnnouncementSerializer
    permission_classes = [AllowAny]
    filterset_fields = ["kind", "is_active"]

    def get_queryset(self):
        now = timezone.now()
        return Announcement.objects.filter(is_active=True, is_deleted=False).filter(
            models_Q_or_now(now)
        )

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsContentManagerOrAbove()]
        return super().get_permissions()


def models_Q_or_now(now):
    from django.db.models import Q
    return (
        Q(starts_at__isnull=True) | Q(starts_at__lte=now)
    ) & (Q(ends_at__isnull=True) | Q(ends_at__gt=now))
