"""User, Role, Profile, AuditLog, AnonymousSession models."""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.models import TimestampedModel
from core.utils import generate_tracking_token, hash_tracking_token


ROLE_CHOICES = [
    ("superadmin", "Super Admin"),
    ("content_manager", "Content Manager"),
    ("case_officer", "Case Officer"),
    ("field_officer", "Field Officer"),
    ("paralegal", "Paralegal"),
    ("partner_org", "Partner Organisation"),
    ("donor", "Donor"),
    ("public", "Public / Anonymous"),
]

SETTLEMENT_ZONES = [
    ("kaptembwo", "Kaptembwo"),
    ("rhonda", "Rhonda"),
    ("mwariki", "Mwariki"),
    ("kivumbini", "Kivumbini"),
    ("flamingo", "Flamingo"),
    ("other", "Other / Not Listed"),
]


class Role(TimestampedModel):
    """Coarse-grained role with optional explicit permission set."""

    name = models.CharField(max_length=64, unique=True)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField(
        "auth.Permission", blank=True, related_name="roles"
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "superadmin")
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimestampedModel):
    """Custom user — email login, role-based access, optional MFA."""

    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    preferred_language = models.CharField(
        max_length=8, choices=[("en", "English"), ("sw", "Kiswahili")], default="en"
    )
    settlement_zone = models.CharField(
        max_length=32, choices=SETTLEMENT_ZONES, blank=True
    )
    role = models.CharField(max_length=32, choices=ROLE_CHOICES, default="public")

    is_anonymous_reporter = models.BooleanField(default=False)
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=64, blank=True)  # TOTP secret, base32
    mfa_pending = models.BooleanField(default=False)  # true after login while awaiting TOTP

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_count = models.PositiveSmallIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    privacy_accepted_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        ordering = ["email"]
        indexes = [
            models.Index(fields=["role"]),
            models.Index(fields=["settlement_zone"]),
        ]

    def __str__(self):
        return f"{self.full_name} <{self.email}>" if self.full_name else self.email

    # helpers
    @property
    def is_locked(self) -> bool:
        return self.locked_until and self.locked_until > timezone.now()

    def has_role(self, *roles) -> bool:
        return self.role in roles

    def record_failed_login(self):
        from django.conf import settings
        self.failed_login_count += 1
        if self.failed_login_count >= 5:
            self.locked_until = timezone.now() + timezone.timedelta(minutes=15)
            self.failed_login_count = 0
        self.save(update_fields=["failed_login_count", "locked_until"])

    def reset_failed_logins(self):
        self.failed_login_count = 0
        self.locked_until = None
        self.save(update_fields=["failed_login_count", "locked_until"])


class UserProfile(TimestampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    bio = models.TextField(blank=True)
    organisation = models.CharField(max_length=200, blank=True)
    title = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"Profile<{self.user.email}>"


class AuditLog(models.Model):
    """Append-only audit log (Section 6.4)."""

    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs"
    )
    action = models.CharField(max_length=64, db_index=True)
    target_model = models.CharField(max_length=64, blank=True)
    target_id = models.CharField(max_length=64, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [models.Index(fields=["user", "action", "timestamp"])]

    def __str__(self):
        return f"{self.user_id} {self.action} {self.target_model}:{self.target_id}"

    def save(self, *args, **kwargs):
        # Section 6.4: append-only — block updates to existing rows
        if self.pk and AuditLog.objects.filter(pk=self.pk).exists():
            return
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        return  # never delete


class AnonymousSession(TimestampedModel):
    """Token-gated session for anonymous case reporters (Section 6.4)."""

    token_hash = models.CharField(max_length=128, unique=True, db_index=True)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"anon<{self.id}>"

    @property
    def is_expired(self) -> bool:
        return self.expires_at < timezone.now()

    @classmethod
    def create(cls, ttl_days: int = 90, ip: str = "", ua: str = ""):
        token = generate_tracking_token()
        return cls.objects.create(
            token_hash=hash_tracking_token(token),
            expires_at=timezone.now() + timezone.timedelta(days=ttl_days),
            ip_address=ip or None,
            user_agent=ua[:512] if ua else "",
        ), token
