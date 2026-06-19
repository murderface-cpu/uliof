"""Event views."""
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from core.exceptions import APIError
from core.permissions import IsCaseOfficerOrAbove, IsContentManagerOrAbove
from .models import Event, EventRegistration
from .serializers import EventRegistrationSerializer, EventSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]
    lookup_field = "id"
    search_fields = ["title", "title_sw", "description", "location"]
    filterset_fields = ["event_type", "settlement_zone", "is_published", "is_online"]
    ordering_fields = ["start_datetime", "created_at"]

    def get_queryset(self):
        qs = Event.objects.all()
        if not (self.request.user.is_authenticated and self.request.user.role in {"superadmin", "content_manager"}):
            qs = qs.filter(is_published=True)
        return qs.filter(is_deleted=False)

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsContentManagerOrAbove()]
        return super().get_permissions()

    @action(detail=False, methods=["get"], url_path="upcoming")
    def upcoming(self, request):
        qs = self.get_queryset().filter(start_datetime__gte=timezone.now()).order_by("start_datetime")[:20]
        ser = self.get_serializer(qs, many=True)
        return Response({"status": "success", "data": ser.data})

    @action(detail=True, methods=["post"], url_path="register", permission_classes=[AllowAny])
    def register(self, request, id=None):
        event = self.get_object()
        if not event.is_upcoming:
            raise APIError("Event has already started or ended.", code="EVENT_PAST", status_code=400)
        if event.seats_remaining <= 0:
            raise APIError("Event is at full capacity.", code="EVENT_FULL", status_code=400)
        data = request.data.copy()
        data["event"] = event.id
        if request.user.is_authenticated and not data.get("email"):
            data["email"] = request.user.email
        if request.user.is_authenticated and not data.get("name"):
            data["name"] = request.user.full_name or request.user.email
        ser = EventRegistrationSerializer(data=data, context={"request": request})
        ser.is_valid(raise_exception=True)
        reg = ser.save(user=request.user if request.user.is_authenticated else None)
        return Response({"status": "success", "data": ser.data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="registrations",
            permission_classes=[IsCaseOfficerOrAbove])
    def registrations(self, request, id=None):
        qs = self.get_object().registrations.all()
        ser = EventRegistrationSerializer(qs, many=True)
        return Response({"status": "success", "data": ser.data})
