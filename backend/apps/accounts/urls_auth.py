"""Auth URLs (login / register / mfa / me / password)."""
from django.urls import path

from .auth_views import (
    AnonymousSessionView,
    LoginView,
    LogoutView,
    MFADisableView,
    MFAEnableView,
    MFALoginView,
    MeView,
    PasswordResetConfirmView,
    PasswordResetView,
    RegisterView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("login/mfa-verify/", MFALoginView.as_view(), name="auth-mfa-verify"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("mfa/enable/", MFAEnableView.as_view(), name="auth-mfa-enable"),
    path("mfa/disable/", MFADisableView.as_view(), name="auth-mfa-disable"),
    path("password/reset/", PasswordResetView.as_view(), name="auth-password-reset"),
    path("password/reset/confirm/", PasswordResetConfirmView.as_view(), name="auth-password-reset-confirm"),
    path("anonymous-session/", AnonymousSessionView.as_view(), name="auth-anon-session"),
]
