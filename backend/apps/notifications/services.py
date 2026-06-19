"""Notification dispatch (email, SMS via Africa's Talking, in-app)."""
import logging

logger = logging.getLogger(__name__)


def send_email(user, subject: str, body: str, metadata=None) -> bool:
    """Send an email via Django's email backend. Returns True on success."""
    from django.conf import settings
    from django.core.mail import send_mail
    from .models import Notification

    notif = Notification.objects.create(
        user=user, kind="email", subject=subject, body=body, metadata=metadata or {},
    )
    try:
        if not user.email or "@anonymised.local" in user.email:
            notif.status = "skipped"
            notif.save(update_fields=["status"])
            return False
        sent = send_mail(
            subject, body, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False
        )
        notif.status = "sent" if sent else "failed"
        notif.save(update_fields=["status"])
        return bool(sent)
    except Exception as exc:  # noqa
        logger.exception("send_email failed: %s", exc)
        notif.status = "failed"
        notif.save(update_fields=["status"])
        return False


def send_sms(user, message: str, metadata=None) -> bool:
    """Send SMS via Africa's Talking (or log in dev)."""
    from .models import Notification
    from django.conf import settings

    notif = Notification.objects.create(
        user=user, kind="sms", body=message, metadata=metadata or {},
    )
    if not user.phone:
        notif.status = "skipped"
        notif.save(update_fields=["status"])
        return False

    api_key = getattr(settings, "AFRICASTALKING_API_KEY", "")
    if not api_key:
        logger.info("[SMS stub] to %s: %s", user.phone, message)
        notif.status = "sent"
        notif.save(update_fields=["status"])
        return True
    try:
        import requests
        resp = requests.post(
            "https://api.africastalking.com/version1/messaging",
            data={"username": "sandbox", "to": user.phone, "message": message},
            headers={"apiKey": api_key, "Accept": "application/json"},
            timeout=10,
        )
        ok = resp.status_code == 200
        notif.status = "sent" if ok else "failed"
        notif.metadata = {"response": resp.text[:500]}
        notif.save(update_fields=["status", "metadata"])
        return ok
    except Exception as exc:  # noqa
        logger.exception("send_sms failed: %s", exc)
        notif.status = "failed"
        notif.save(update_fields=["status"])
        return False


def create_in_app(user, subject: str, body: str, metadata=None):
    from .models import Notification
    return Notification.objects.create(
        user=user, kind="in_app", subject=subject, body=body, metadata=metadata or {},
    )


# ── Domain-specific helpers ─────────────────────────────────────────────
def notify_case_intake(case):
    """Notify survivor + assigned officer about a new case."""
    body = (
        f"Your case {case.case_number} has been received and assigned status: {case.status}. "
        f"You will be contacted within 48 hours. — Haki Yetu"
    )
    if case.survivor_id:
        send_sms(case.survivor, f"[Haki Yetu] {body}", metadata={"case_id": case.id})
        send_email(
            case.survivor,
            f"Case {case.case_number} received",
            body,
            metadata={"case_id": case.id},
        )
    if case.assigned_officer_id:
        create_in_app(
            case.assigned_officer,
            f"New case assigned: {case.case_number}",
            f"Type: {case.get_type_display()} | Severity: {case.severity} | Zone: {case.settlement_zone}",
            metadata={"case_id": case.id},
        )


def send_weekly_summary(officer, cases_qs):
    body = f"Weekly case summary for {officer.full_name or officer.email}:\n\n"
    counts = {
        "open": cases_qs.exclude(status__in=["resolved", "closed"]).count(),
        "critical": cases_qs.filter(severity="critical").count(),
        "closed_this_week": cases_qs.filter(status__in=["resolved", "closed"]).count(),
    }
    body += f"Open: {counts['open']}\nCritical: {counts['critical']}\nClosed this week: {counts['closed_this_week']}\n"
    send_email(officer, "Weekly case summary", body, metadata={"counts": counts})
