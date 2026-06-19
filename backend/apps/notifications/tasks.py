"""Notification tasks."""
import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task
def send_password_reset_email(user_id: int):
    from apps.accounts.models import User
    from .services import send_email
    from django.contrib.auth.tokens import default_token_generator
    from django.utils.http import urlsafe_base64_encode

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(str(user.id).encode())
    body = (
        f"Hi {user.full_name or user.email},\n\n"
        f"Use the link below to reset your Haki Yetu password:\n"
        f"/password-reset/confirm/?uid={uid}&token={token}\n\n"
        f"If you did not request this, ignore this email.\n"
    )
    send_email(user, "Reset your Haki Yetu password", body, metadata={"uid": uid, "token": token})
