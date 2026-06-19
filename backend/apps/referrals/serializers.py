"""Referral serializers."""
from rest_framework import serializers

from .models import Organisation, ReferralRequest, Service


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["id", "organisation", "service_name", "description", "is_free", "availability"]


class OrganisationSerializer(serializers.ModelSerializer):
    services = ServiceSerializer(many=True, read_only=True)

    class Meta:
        model = Organisation
        fields = [
            "id", "name", "org_type", "settlement_zone", "contact_name", "phone", "email",
            "address", "is_24hr", "is_active", "latitude", "longitude", "description", "website",
            "services",
        ]


class ReferralRequestSerializer(serializers.ModelSerializer):
    organisation_name = serializers.CharField(source="organisation.name", read_only=True)
    case_number = serializers.CharField(source="case.case_number", read_only=True)

    class Meta:
        model = ReferralRequest
        fields = [
            "id", "case", "case_number", "organisation", "organisation_name",
            "service", "status", "notes", "outcome_notes", "responded_at",
            "requested_by", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "organisation_name", "case_number", "created_at", "updated_at"]
