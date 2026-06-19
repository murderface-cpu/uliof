"""Organisation, Service, ReferralRequest models."""
from django.db import models

from core.models import SoftDeleteModel, TimestampedModel


class Organisation(TimestampedModel, SoftDeleteModel):
    ORG_TYPES = [
        ("legal_aid", "Legal Aid"),
        ("shelter", "Shelter"),
        ("hospital", "Hospital / Clinic"),
        ("police", "Police"),
        ("ngo", "NGO"),
        ("cbo", "Community-Based Organisation"),
        ("government", "Government"),
        ("other", "Other"),
    ]
    name = models.CharField(max_length=200)
    org_type = models.CharField(max_length=20, choices=ORG_TYPES, default="ngo")
    settlement_zone = models.CharField(max_length=32, blank=True)
    contact_name = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=300, blank=True)
    is_24hr = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_org_type_display()})"


class Service(TimestampedModel):
    organisation = models.ForeignKey(Organisation, on_delete=models.CASCADE, related_name="services")
    service_name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    is_free = models.BooleanField(default=True)
    availability = models.CharField(max_length=120, blank=True)  # e.g. "Mon-Fri 8-5"

    class Meta:
        ordering = ["service_name"]

    def __str__(self):
        return f"{self.service_name} — {self.organisation.name}"


class ReferralRequest(TimestampedModel):
    STATUS = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("declined", "Declined"),
        ("completed", "Completed"),
    ]
    case = models.ForeignKey("cases.Case", on_delete=models.CASCADE, related_name="referral_requests")
    organisation = models.ForeignKey(Organisation, on_delete=models.CASCADE, related_name="referral_requests")
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    notes = models.TextField(blank=True)
    outcome_notes = models.TextField(blank=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    requested_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.case.case_number} → {self.organisation.name} [{self.status}]"
