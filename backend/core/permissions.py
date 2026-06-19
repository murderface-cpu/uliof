"""Custom DRF permission classes for Haki Yetu role-based access."""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsSuperAdmin(BasePermission):
    """Full system access."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == "superadmin")


class IsContentManagerOrAbove(BasePermission):
    """Create/edit CMS, resources, events."""
    allowed = {"superadmin", "content_manager"}

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role in self.allowed


class IsCaseOfficerOrAbove(BasePermission):
    """View/manage assigned cases, referrals."""
    allowed = {"superadmin", "case_officer", "paralegal"}

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return request.user.role in {"superadmin", "case_officer", "paralegal", "field_officer", "donor", "partner_org"}
        return request.user.role in self.allowed


class IsFieldOfficerOrAbove(BasePermission):
    """Create cases, submit field reports."""
    allowed = {"superadmin", "field_officer", "case_officer", "paralegal"}

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.role in self.allowed


class IsPartnerOrgOrAbove(BasePermission):
    allowed = {"superadmin", "partner_org", "case_officer", "paralegal", "field_officer", "donor"}

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.role in self.allowed


class IsDonorOrAbove(BasePermission):
    """Read-only impact dashboards."""
    allowed = {"superadmin", "donor", "case_officer", "paralegal", "field_officer"}

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.user.role in self.allowed


class IsOwnerOrSuperAdmin(BasePermission):
    """Object-level: user is the object's owner, or a superadmin."""

    def has_object_permission(self, request, view, obj):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role == "superadmin":
            return True
        owner = getattr(obj, "created_by", None) or getattr(obj, "user", None) or getattr(obj, "survivor", None)
        return owner == request.user
