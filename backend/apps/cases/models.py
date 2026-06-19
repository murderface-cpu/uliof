"""Case, CaseType, CaseUpdate, CaseDocument, CaseSafety, CaseReferral models."""
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.models import SoftDeleteModel, TimestampedModel
from core.utils import generate_case_number, generate_tracking_token, hash_tracking_token

CASE_STATUS = [
    ("intake", "Intake"),
    ("assessment", "Assessment"),
    ("active", "Active"),
    ("referred", "Referred"),
    ("escalated", "Escalated"),
    ("resolved", "Resolved"),
    ("closed", "Closed"),
]

CASE_TYPES = [
    ("gbv", "Gender-Based Violence"),
    ("land", "Land / Housing Rights"),
    ("custody", "Child Custody"),
    ("economic", "Economic Abuse"),
    ("health", "Health / Reproductive"),
    ("child_rights", "Child Rights"),
    ("other", "Other"),
]

SEVERITY = [
    ("low", "Low"),
    ("medium", "Medium"),
    ("high", "High"),
    ("critical", "Critical"),
]


class CaseType(TimestampedModel):
    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class CaseQuerySet(models.QuerySet):
    def for_user(self, user):
        if user.role == "superadmin":
            return self
        if user.role in {"case_officer", "paralegal", "field_officer"}:
            # officers can see cases in their zone + assigned to them
            return self.filter(
                models.Q(assigned_officer=user) | models.Q(settlement_zone=user.settlement_zone)
            )
        if user.role == "donor":
            return self.filter(is_anonymous=False)
        # survivors: only their own
        return self.filter(survivor=user)

    def open(self):
        return self.exclude(status__in=["resolved", "closed"])


class CaseManager(models.Manager.from_queryset(CaseQuerySet)):
    pass


class Case(TimestampedModel, SoftDeleteModel):
    case_number = models.CharField(max_length=32, unique=True, db_index=True, default=generate_case_number)
    status = models.CharField(max_length=20, choices=CASE_STATUS, default="intake")
    type = models.CharField(max_length=20, choices=CASE_TYPES, default="other")
    severity = models.CharField(max_length=10, choices=SEVERITY, default="medium")
    title = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)

    survivor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="cases_as_survivor",
    )
    assigned_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="cases_assigned",
    )
    settlement_zone = models.CharField(max_length=32, blank=True)
    location_detail = models.CharField(max_length=300, blank=True)
    is_anonymous = models.BooleanField(default=False)
    incident_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    # anonymous reporter can track via token_hash
    tracking_token_hash = models.CharField(max_length=128, blank=True, db_index=True)

    objects = CaseManager()

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "type"]),
            models.Index(fields=["settlement_zone", "status"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return f"{self.case_number} [{self.status}]"

    def save(self, *args, **kwargs):
        if self.status in ("resolved", "closed") and not self.closed_at:
            self.closed_at = timezone.now()
        super().save(*args, **kwargs)

    def assign_tracking_token(self) -> str:
        token = generate_tracking_token()
        self.tracking_token_hash = hash_tracking_token(token)
        self.save(update_fields=["tracking_token_hash"])
        return token


class CaseUpdate(TimestampedModel):
    UPDATE_TYPES = [
        ("status_change", "Status Change"),
        ("note", "Note"),
        ("escalation", "Escalation"),
        ("referral", "Referral"),
    ]

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="updates")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    note = models.TextField()
    update_type = models.CharField(max_length=20, choices=UPDATE_TYPES, default="note")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.case.case_number} - {self.update_type} @ {self.created_at:%Y-%m-%d %H:%M}"


class CaseDocument(TimestampedModel):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="documents")
    file = models.FileField(upload_to="case_documents/%Y/%m/")
    document_type = models.CharField(max_length=64, default="evidence")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    is_sensitive = models.BooleanField(default=True)
    original_filename = models.CharField(max_length=300, blank=True)
    size_bytes = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.case.case_number} - {self.document_type}"


class CaseSafety(TimestampedModel):
    case = models.OneToOneField(Case, on_delete=models.CASCADE, related_name="safety")
    immediate_danger = models.BooleanField(default=False)
    shelter_needed = models.BooleanField(default=False)
    medical_needed = models.BooleanField(default=False)
    legal_aid_needed = models.BooleanField(default=False)
    counselling_needed = models.BooleanField(default=False)
    police_report_needed = models.BooleanField(default=False)
    other_needs = models.TextField(blank=True)

    def __str__(self):
        return f"Safety<{self.case.case_number}>"


class CaseReferral(TimestampedModel):
    REFERRAL_STATUS = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("declined", "Declined"),
        ("completed", "Completed"),
    ]

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="referrals")
    referred_to = models.ForeignKey(
        "referrals.Organisation", on_delete=models.SET_NULL, null=True, related_name="case_referrals"
    )
    referral_type = models.CharField(max_length=64, default="general")
    status = models.CharField(max_length=20, choices=REFERRAL_STATUS, default="pending")
    notes = models.TextField(blank=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    outcome_notes = models.TextField(blank=True)
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.case.case_number} → {self.referred_to} [{self.status}]"
