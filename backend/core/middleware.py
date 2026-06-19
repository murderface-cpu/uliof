"""Project-wide middleware: audit log + anonymous session resolution."""
from django.utils.deprecation import MiddlewareMixin


class AuditLogMiddleware(MiddlewareMixin):
    """Attach request to a thread-local for models.audit.audit_log()."""

    def process_request(self, request):
        # Lazy import to avoid circular
        from . import audit
        audit.set_request(request)


class AnonymousSessionMiddleware(MiddlewareMixin):
    """Resolve anonymous session token from header / cookie into request._anon_session."""

    def process_request(self, request):
        token = (
            request.headers.get("X-Anonymous-Token")
            or request.COOKIES.get("hy_anon_token")
        )
        request.anonymous_token = token
        request.anonymous_session = None
        if token:
            from apps.accounts.models import AnonymousSession
            try:
                request.anonymous_session = AnonymousSession.objects.get(token=token, is_active=True)
            except AnonymousSession.DoesNotExist:
                pass
