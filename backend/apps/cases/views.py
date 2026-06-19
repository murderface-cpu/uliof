"""Case views — list/create/detail/updates/documents/safety/referrals/anonymous tracking."""
import hashlib
import logging
import os
import uuid

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from rest_framework import status as drf_status, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.audit import get_request
from core.exceptions import APIError
from core.permissions import IsCaseOfficerOrAbove, IsFieldOfficerOrAbove
from core.utils import hash_tracking_token
from .models import (
    Case,
    CaseDocument,
    CaseReferral,
    CaseSafety,
    CaseType,
    CaseUpdate,
)
from .serializers import (
    CaseDocumentSerializer,
    CaseIntakeSerializer,
    CaseReferralSerializer,
    CaseSafetySerializer,
    CaseSerializer,
    CaseTypeSerializer,
    CaseUpdateSerializer,
)
from .tasks import send_case_intake_confirmation

logger = logging.getLogger(__name__)


def _audit(action, user=None, case=None, metadata=None):
    from apps.accounts.models import AuditLog
    request = get_request()
    AuditLog.objects.create(
        user=user,
        action=action,
        target_model="Case",
        target_id=str(case.id) if case else "",
        metadata=metadata or {},
        ip_address=(request.META.get("REMOTE_ADDR") or None) if request else None,
        user_agent=(request.META.get("HTTP_USER_AGENT", "")[:512] if request else ""),
    )


class CaseTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CaseType.objects.all()
    serializer_class = CaseTypeSerializer
    permission_classes = [AllowAny]
    pagination_class = None


class CaseViewSet(viewsets.ModelViewSet):
    """List, create, retrieve, update cases. Authenticated users only."""

    serializer_class = CaseSerializer
    permission_classes = [IsAuthenticated, IsFieldOfficerOrAbove]
    filterset_fields = ["status", "type", "severity", "settlement_zone", "is_anonymous", "assigned_officer"]
    search_fields = ["case_number", "title", "description", "location_detail"]
    ordering_fields = ["created_at", "updated_at", "severity", "status"]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get_queryset(self):
        qs = Case.objects.select_related("survivor", "assigned_officer").prefetch_related("updates", "documents")
        return qs.for_user(self.request.user).filter(is_deleted=False)

    def get_serializer_class(self):
        if self.action == "create":
            return CaseIntakeSerializer
        return CaseSerializer

    def perform_create(self, serializer):
        case = serializer.save()
        _audit("case.create", user=self.request.user, case=case,
               metadata={"type": case.type, "anonymous": case.is_anonymous})

    @action(detail=False, methods=["get"], url_path="my")
    def my_cases(self, request):
        """Cases the current user is the survivor of."""
        qs = Case.objects.filter(survivor=request.user, is_deleted=False)
        page = self.paginate_queryset(qs)
        ser = CaseSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(ser.data)
        return Response({"status": "success", "data": ser.data})

    @action(detail=True, methods=["get", "post"], url_path="updates")
    def updates(self, request, pk=None):
        case = self.get_object()
        if request.method.lower() == "get":
            qs = case.updates.select_related("author").all()
            ser = CaseUpdateSerializer(qs, many=True, context={"request": request})
            return Response({"status": "success", "data": ser.data})
        # POST
        if request.user.role not in {"superadmin", "case_officer", "paralegal", "field_officer"}:
            raise APIError("Not allowed to add updates.", code="FORBIDDEN", status_code=403)
        ser = CaseUpdateSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        update = ser.save(case=case, author=request.user)
        _audit("case.update.add", user=request.user, case=case, metadata={"type": update.update_type})
        return Response({"status": "success", "data": CaseUpdateSerializer(update).data},
                        status=drf_status.HTTP_201_CREATED)

    @action(detail=True, methods=["get", "post"], url_path="documents",
            parser_classes=[MultiPartParser, FormParser, JSONParser])
    def documents(self, request, pk=None):
        case = self.get_object()
        if request.method.lower() == "get":
            qs = case.documents.all()
            ser = CaseDocumentSerializer(qs, many=True, context={"request": request})
            return Response({"status": "success", "data": ser.data})
        # POST — upload
        f = request.FILES.get("file")
        if not f:
            raise APIError("No file provided.", code="NO_FILE", status_code=400, field_errors={"file": "Required."})
        ext = (f.name.rsplit(".", 1)[-1] or "").lower()
        if ext not in settings.CASE_DOCUMENT_ALLOWED_EXT:
            raise APIError("Unsupported file type.", code="UNSUPPORTED_FILE",
                            field_errors={"file": f"Allowed: {', '.join(settings.CASE_DOCUMENT_ALLOWED_EXT)}"})
        if f.size > settings.CASE_DOCUMENT_MAX_BYTES:
            raise APIError("File too large.", code="FILE_TOO_LARGE",
                            field_errors={"file": "Max 10 MB."})
        doc = CaseDocument.objects.create(
            case=case,
            file=f,
            document_type=request.data.get("document_type", "evidence"),
            uploaded_by=request.user,
            is_sensitive=True,
            original_filename=f.name[:300],
            size_bytes=f.size,
        )
        _audit("case.document.upload", user=request.user, case=case,
               metadata={"filename": doc.original_filename, "size": doc.size_bytes})
        return Response({"status": "success", "data": CaseDocumentSerializer(doc, context={"request": request}).data},
                        status=drf_status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], url_path=r"documents/(?P<doc_id>\d+)")
    def delete_document(self, request, pk=None, doc_id=None):
        case = self.get_object()
        try:
            doc = case.documents.get(pk=doc_id)
        except CaseDocument.DoesNotExist:
            raise APIError("Document not found.", code="NOT_FOUND", status_code=404)
        if request.user.role != "superadmin" and doc.uploaded_by != request.user:
            raise APIError("Cannot delete another user's document.", code="FORBIDDEN", status_code=403)
        _audit("case.document.delete", user=request.user, case=case, metadata={"doc_id": doc_id})
        doc.delete()
        return Response(status=drf_status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "patch"], url_path="safety")
    def safety(self, request, pk=None):
        case = self.get_object()
        safety, _ = CaseSafety.objects.get_or_create(case=case)
        if request.method.lower() == "get":
            return Response({"status": "success", "data": CaseSafetySerializer(safety).data})
        if request.user.role not in {"superadmin", "case_officer", "paralegal", "field_officer"}:
            raise APIError("Not allowed.", code="FORBIDDEN", status_code=403)
        ser = CaseSafetySerializer(safety, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        if ser.validated_data.get("immediate_danger"):
            case.severity = "critical"
            case.save(update_fields=["severity"])
        _audit("case.safety.update", user=request.user, case=case)
        return Response({"status": "success", "data": ser.data})

    @action(detail=True, methods=["post"], url_path="referral")
    def make_referral(self, request, pk=None):
        case = self.get_object()
        if request.user.role not in {"superadmin", "case_officer", "paralegal", "field_officer"}:
            raise APIError("Not allowed.", code="FORBIDDEN", status_code=403)
        ser = CaseReferralSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        ref = ser.save(case=case, requested_by=request.user)
        CaseUpdate.objects.create(case=case, author=request.user, note=f"Referred to {ref.referred_to}",
                                   update_type="referral",
                                   metadata={"referral_id": ref.id, "organisation": str(ref.referred_to)})
        if case.status not in {"referred", "resolved", "closed"}:
            case.status = "referred"
            case.save(update_fields=["status"])
        _audit("case.referral.create", user=request.user, case=case,
               metadata={"organisation_id": ref.referred_to_id})
        return Response({"status": "success", "data": ser.data}, status=drf_status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="escalate")
    def escalate(self, request, pk=None):
        case = self.get_object()
        case.status = "escalated"
        case.severity = "critical"
        case.save(update_fields=["status", "severity"])
        CaseUpdate.objects.create(case=case, author=request.user,
                                   note=request.data.get("note", "Escalated."),
                                   update_type="escalation")
        _audit("case.escalate", user=request.user, case=case)
        return Response({"status": "success", "data": CaseSerializer(case, context={"request": request}).data})

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        case = self.get_object()
        case.status = "closed"
        case.closed_at = timezone.now()
        case.save(update_fields=["status", "closed_at"])
        CaseUpdate.objects.create(case=case, author=request.user,
                                   note=request.data.get("note", "Case closed."),
                                   update_type="status_change",
                                   metadata={"new_status": "closed"})
        _audit("case.close", user=request.user, case=case)
        return Response({"status": "success", "data": CaseSerializer(case, context={"request": request}).data})

    @action(detail=True, methods=["post"], url_path="reopen")
    def reopen(self, request, pk=None):
        case = self.get_object()
        case.status = "active"
        case.closed_at = None
        case.save(update_fields=["status", "closed_at"])
        CaseUpdate.objects.create(case=case, author=request.user,
                                   note="Case reopened.", update_type="status_change",
                                   metadata={"new_status": "active"})
        _audit("case.reopen", user=request.user, case=case)
        return Response({"status": "success", "data": CaseSerializer(case, context={"request": request}).data})


# ── Anonymous intake (no auth) ────────────────────────────────────────────
class AnonymousIntakeView(APIView):
    """Submit an anonymous case and receive a tracking token."""

    permission_classes = [AllowAny]
    throttle_scope = "intake"

    def post(self, request):
        ser = CaseIntakeSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        # Force anonymous flag
        ser.validated_data["is_anonymous"] = True
        ser.validated_data["survivor"] = None
        case = ser.save()
        # Use the anon session from middleware if present
        if getattr(request, "anonymous_session", None):
            request.anonymous_session.metadata = request.anonymous_session.metadata or {}
            request.anonymous_session.save()
        _audit("case.anonymous.create", case=case)
        return Response(
            {"status": "success", "data": {
                "case_number": case.case_number,
                "tracking_token": case._tracking_token,
                "status": case.status,
                "message": "Save your tracking token securely. You will need it to check status updates.",
            }},
            status=drf_status.HTTP_201_CREATED,
        )


class AnonymousTrackView(APIView):
    """Look up a case by its tracking token. No auth."""

    permission_classes = [AllowAny]
    throttle_scope = "intake"

    def get(self, request, token):
        token_hash = hash_tracking_token(token)
        try:
            case = Case.objects.get(tracking_token_hash=token_hash, is_deleted=False)
        except Case.DoesNotExist:
            raise APIError("Invalid tracking token.", code="INVALID_TOKEN", status_code=404)
        # Only return safe fields to anonymous caller
        updates = list(case.updates.values("update_type", "note", "created_at"))
        return Response(
            {"status": "success", "data": {
                "case_number": case.case_number,
                "status": case.status,
                "type": case.type,
                "settlement_zone": case.settlement_zone,
                "created_at": case.created_at,
                "closed_at": case.closed_at,
                "updates": updates,
            }}
        )
