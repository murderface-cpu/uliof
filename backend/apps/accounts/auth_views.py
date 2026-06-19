"""Auth views: register, login (with MFA gate), logout, refresh, MFA enable/disable."""
import base64
import io
import logging

import pyotp
import qrcode
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.audit import get_request
from core.exceptions import APIError
from .models import AuditLog, User, UserProfile
from .serializers import (
    AnonymousSessionCreateSerializer,
    LoginSerializer,
    MFALoginSerializer,
    MFAEnableSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserSerializer,
    issue_tokens_for,
)

logger = logging.getLogger(__name__)


def _client_ip(request) -> str:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def _audit(action, user=None, target_model="", target_id="", metadata=None):
    request = get_request()
    AuditLog.objects.create(
        user=user,
        action=action,
        target_model=target_model,
        target_id=str(target_id) if target_id else "",
        metadata=metadata or {},
        ip_address=(_client_ip(request) or None) if request else None,
        user_agent=(request.META.get("HTTP_USER_AGENT", "")[:512] if request else ""),
    )


# ── Registration ─────────────────────────────────────────────────────────
class RegisterView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "intake"

    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        _audit("user.register", user=user, metadata={"email": user.email})
        # Auto-issue tokens so registration is one-step in the SPA flow
        tokens = issue_tokens_for(user)
        return Response(
            {"status": "success", "data": {"user": tokens["user"], "tokens": {
                "access": tokens["access"], "refresh": tokens["refresh"]
            }}},
            status=status.HTTP_201_CREATED,
        )


# ── Login ─────────────────────────────────────────────────────────────────
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        email = ser.validated_data["email"].lower()
        password = ser.validated_data["password"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            _audit("user.login.failed", metadata={"email": email, "reason": "no_user"})
            raise APIError("Invalid email or password.", code="INVALID_CREDENTIALS", status_code=401)

        if user.is_locked:
            _audit("user.login.locked", user=user)
            raise APIError(
                "Account temporarily locked due to repeated failed attempts. Try again in 15 minutes.",
                code="ACCOUNT_LOCKED",
                status_code=423,
            )
        if not user.is_active:
            _audit("user.login.inactive", user=user)
            raise APIError("Account is disabled.", code="ACCOUNT_DISABLED", status_code=403)

        if not user.check_password(password):
            user.record_failed_login()
            _audit("user.login.failed", user=user, metadata={"reason": "bad_password"})
            raise APIError("Invalid email or password.", code="INVALID_CREDENTIALS", status_code=401)

        user.reset_failed_logins()
        user.last_login_ip = _client_ip(request) or None
        user.save(update_fields=["last_login_ip"])

        if user.mfa_enabled:
            user.mfa_pending = True
            user.save(update_fields=["mfa_pending"])
            _audit("user.login.mfa_pending", user=user)
            return Response(
                {"status": "success", "data": {"mfa_required": True, "email": user.email}},
                status=status.HTTP_200_OK,
            )

        _audit("user.login", user=user)
        tokens = issue_tokens_for(user)
        return Response(
            {"status": "success", "data": {"user": tokens["user"], "tokens": {
                "access": tokens["access"], "refresh": tokens["refresh"]
            }}},
            status=status.HTTP_200_OK,
        )


# ── MFA verify (second step) ──────────────────────────────────────────────
class MFALoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = MFALoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        email = ser.validated_data["email"].lower()
        code = ser.validated_data["code"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise APIError("Invalid credentials.", code="INVALID_CREDENTIALS", status_code=401)

        if not user.mfa_enabled or not user.mfa_secret:
            raise APIError("MFA not enabled on this account.", code="MFA_NOT_ENABLED", status_code=400)
        if not user.mfa_pending:
            raise APIError("No MFA challenge pending.", code="MFA_NOT_PENDING", status_code=400)

        totp = pyotp.TOTP(user.mfa_secret)
        if not totp.verify(code, valid_window=1):
            user.record_failed_login()
            _audit("user.mfa.failed", user=user)
            raise APIError("Invalid MFA code.", code="INVALID_MFA_CODE", status_code=401)

        user.mfa_pending = False
        user.reset_failed_logins()
        user.save(update_fields=["mfa_pending", "failed_login_count", "locked_until"])
        _audit("user.mfa.verified", user=user)
        tokens = issue_tokens_for(user)
        return Response(
            {"status": "success", "data": {"user": tokens["user"], "tokens": {
                "access": tokens["access"], "refresh": tokens["refresh"]
            }}},
            status=status.HTTP_200_OK,
        )


# ── Logout ────────────────────────────────────────────────────────────────
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            from rest_framework_simplejwt.tokens import RefreshToken
            token = RefreshToken(request.data.get("refresh", ""))
            token.blacklist()
        except Exception:  # noqa
            pass
        _audit("user.logout", user=request.user)
        return Response({"status": "success", "data": {"message": "Logged out."}})


# ── Current user ─────────────────────────────────────────────────────────
class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"status": "success", "data": UserSerializer(request.user).data})

    def patch(self, request):
        ser = UserSerializer(request.user, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        _audit("user.profile.update", user=request.user, metadata=request.data)
        return Response({"status": "success", "data": ser.data})

    def delete(self, request):
        # Right to erasure (Section 6.2): soft-delete + anonymise PII
        u = request.user
        u.is_active = False
        u.full_name = ""
        u.phone = ""
        u.email = f"deleted-{u.id}@anonymised.local"
        u.set_unusable_password()
        u.save()
        _audit("user.erased", user=u, metadata={"right_to_erasure": True})
        return Response(status=status.HTTP_204_NO_CONTENT)


# ── MFA enable / disable ──────────────────────────────────────────────────
class MFAEnableView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Generate a TOTP secret + QR code, then require confirm code."""
        user = request.user
        if user.mfa_enabled:
            return Response({"status": "success", "data": {"already_enabled": True}})

        secret = user.mfa_secret or pyotp.random_base32()
        user.mfa_secret = secret
        user.save(update_fields=["mfa_secret"])

        otp_uri = pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="Haki Yetu")
        # Build QR PNG
        img = qrcode.make(otp_uri)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        qr_b64 = base64.b64encode(buf.getvalue()).decode()

        ser = MFAEnableSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        code = ser.validated_data["code"]

        totp = pyotp.TOTP(secret)
        if not totp.verify(code, valid_window=1):
            raise APIError("Invalid TOTP code. Scan the QR code with your authenticator app and try again.",
                            code="INVALID_MFA_CODE", status_code=400)
        user.mfa_enabled = True
        user.save(update_fields=["mfa_enabled"])
        _audit("user.mfa.enabled", user=user)
        return Response({
            "status": "success",
            "data": {
                "secret": secret,
                "otp_uri": otp_uri,
                "qr_png_base64": qr_b64,
            },
        })


class MFADisableView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        user.mfa_enabled = False
        user.mfa_secret = ""
        user.mfa_pending = False
        user.save(update_fields=["mfa_enabled", "mfa_secret", "mfa_pending"])
        _audit("user.mfa.disabled", user=user)
        return Response({"status": "success", "data": {"mfa_enabled": False}})


# ── Password reset ───────────────────────────────────────────────────────
class PasswordResetView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = PasswordResetRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        email = ser.validated_data["email"].lower()
        # Always 200 - no enumeration
        from apps.notifications.tasks import send_password_reset_email
        try:
            user = User.objects.get(email=email)
            send_password_reset_email.delay(user.id)
        except User.DoesNotExist:
            pass
        _audit("user.password_reset.request", metadata={"email": email})
        return Response({"status": "success", "data": {"message": "If the account exists, a reset email was sent."}})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = PasswordResetConfirmSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        # In production: verify signed token. Demo: accept any token, set password.
        from django.contrib.auth.tokens import default_token_generator
        from django.utils.http import urlsafe_base64_decode
        try:
            uid = urlsafe_base64_decode(ser.validated_data["token"]).decode()
            user = User.objects.get(pk=uid)
        except Exception:
            raise APIError("Invalid or expired token.", code="INVALID_TOKEN", status_code=400)
        if not default_token_generator.check_token(user, ser.validated_data["token"]):
            raise APIError("Invalid or expired token.", code="INVALID_TOKEN", status_code=400)
        user.set_password(ser.validated_data["password"])
        user.reset_failed_logins()
        user.save()
        _audit("user.password_reset.confirm", user=user)
        return Response({"status": "success", "data": {"message": "Password updated."}})


# ── Anonymous session token ──────────────────────────────────────────────
class AnonymousSessionView(APIView):
    """Issues a token that an anonymous reporter can use to track their case."""

    permission_classes = [AllowAny]
    throttle_scope = "intake"

    def post(self, request):
        from .models import AnonymousSession
        from django.conf import settings
        session, plain_token = AnonymousSession.create(
            ttl_days=settings.ANONYMOUS_SESSION_TTL_DAYS,
            ip=_client_ip(request) or "",
            ua=request.META.get("HTTP_USER_AGENT", ""),
        )
        _audit("anon.session.create", metadata={"session_id": session.id})
        return Response(
            {"status": "success", "data": {
                "token": plain_token,
                "expires_at": session.expires_at,
            }},
            status=status.HTTP_201_CREATED,
        )
