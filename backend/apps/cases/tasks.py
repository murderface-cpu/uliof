"""Celery tasks for cases app."""
import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_case_intake_confirmation(self, case_id: int):
    """Notify survivor + assigned officer of a new case."""
    from .models import Case
    from apps.notifications.services import notify_case_intake

    try:
        case = Case.objects.select_related("survivor", "assigned_officer").get(pk=case_id)
    except Case.DoesNotExist:
        logger.warning("send_case_intake_confirmation: case %s not found", case_id)
        return

    try:
        notify_case_intake(case)
    except Exception as exc:  # noqa
        logger.exception("send_case_intake_confirmation failed for case %s", case_id)
        raise self.retry(exc=exc)


@shared_task
def escalate_stale_cases():
    """Flag cases that have not been updated in 14 days."""
    from .models import Case, CaseUpdate
    threshold = timezone.now() - timedelta(days=14)
    stale = Case.objects.filter(is_deleted=False).exclude(status__in=["resolved", "closed"])
    escalated = 0
    for case in stale:
        last_update = case.updates.order_by("-created_at").first()
        last_change = (last_update.created_at if last_update else case.updated_at)
        if last_change and last_change < threshold:
            case.severity = "high" if case.severity in {"low", "medium"} else case.severity
            case.status = "escalated" if case.status not in {"active", "referred"} else case.status
            case.save(update_fields=["severity", "status"])
            CaseUpdate.objects.create(
                case=case, author=None,
                note=f"Auto-escalated: no updates in {(timezone.now() - last_change).days} days.",
                update_type="escalation",
                metadata={"auto": True},
            )
            escalated += 1
    logger.info("escalate_stale_cases: %d cases escalated", escalated)
    return escalated


@shared_task
def generate_weekly_case_summary():
    """Email each case officer a weekly summary of their cases."""
    from apps.accounts.models import User
    from .models import Case
    from apps.notifications.services import send_weekly_summary

    officers = User.objects.filter(role__in=["case_officer", "superadmin"], is_active=True)
    sent = 0
    for officer in officers:
        qs = Case.objects.filter(is_deleted=False)
        if officer.role != "superadmin":
            qs = qs.filter(assigned_officer=officer)
        send_weekly_summary(officer, qs)
        sent += 1
    return sent


@shared_task
def purge_anonymous_sessions():
    """Remove expired anonymous sessions per Section 6.4 / 6.1."""
    from apps.accounts.models import AnonymousSession

    cutoff = timezone.now() - timedelta(days=settings.ANONYMOUS_SESSION_TTL_DAYS)
    deleted, _ = AnonymousSession.objects.filter(created_at__lt=cutoff).delete()
    logger.info("purge_anonymous_sessions: deleted %s sessions", deleted)
    return deleted
