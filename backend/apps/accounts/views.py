"""User management (admin) + audit log views."""
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.audit import get_request
from core.permissions import IsSuperAdmin
from .models import AuditLog, Role, User
from .serializers import AuditLogSerializer, RoleSerializer, UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("-created_at")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    search_fields = ["email", "full_name", "phone"]
    filterset_fields = ["role", "is_active", "settlement_zone", "mfa_enabled"]
    ordering_fields = ["created_at", "email", "role"]

    def get_object(self):
        obj = super().get_object()
        # Section 6.4: case data scoping — but User mgmt is admin-only
        return obj

    @action(detail=True, methods=["patch"], url_path="role")
    def set_role(self, request, pk=None):
        user = self.get_object()
        new_role = request.data.get("role")
        if new_role not in dict(User._meta.get_field("role").choices):
            from core.exceptions import APIError
            raise APIError("Invalid role.", code="INVALID_ROLE", status_code=400)
        old = user.role
        user.role = new_role
        user.save(update_fields=["role"])
        AuditLog.objects.create(
            user=request.user,
            action="user.role.change",
            target_model="User",
            target_id=str(user.id),
            metadata={"from": old, "to": new_role},
            ip_address=get_request().META.get("REMOTE_ADDR") if get_request() else None,
        )
        return Response({"status": "success", "data": UserSerializer(user).data})

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        user = self.get_object()
        user.is_active = False
        user.save(update_fields=["is_active"])
        return Response({"status": "success", "data": UserSerializer(user).data})

    @action(detail=True, methods=["post"], url_path="reactivate")
    def reactivate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.save(update_fields=["is_active"])
        return Response({"status": "success", "data": UserSerializer(user).data})


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all().order_by("-timestamp")
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    search_fields = ["action", "target_model", "target_id", "user__email"]
    filterset_fields = ["action", "target_model", "user"]
    ordering_fields = ["timestamp"]
