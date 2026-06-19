"""Serializers for cases."""
from rest_framework import serializers

from apps.accounts.models import User
from .models import (
    Case,
    CaseDocument,
    CaseReferral,
    CaseSafety,
    CaseType,
    CaseUpdate,
)


class CaseTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseType
        fields = ["id", "name", "slug", "description"]


class CaseUpdateSerializer(serializers.ModelSerializer):
    author_email = serializers.CharField(source="author.email", read_only=True, default=None)
    author_name = serializers.CharField(source="author.full_name", read_only=True, default=None)

    class Meta:
        model = CaseUpdate
        fields = ["id", "case", "author", "author_email", "author_name", "note", "update_type", "metadata", "created_at"]
        read_only_fields = ["id", "author", "author_email", "author_name", "created_at"]


class CaseDocumentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    uploaded_by_email = serializers.CharField(source="uploaded_by.email", read_only=True, default=None)

    class Meta:
        model = CaseDocument
        fields = [
            "id", "case", "file", "file_url", "document_type", "is_sensitive",
            "uploaded_by", "uploaded_by_email", "original_filename", "size_bytes", "created_at",
        ]
        read_only_fields = ["id", "file_url", "uploaded_by_email", "uploaded_by", "size_bytes", "created_at"]

    def get_file_url(self, obj):
        if not obj.file:
            return None
        request = self.context.get("request")
        try:
            return request.build_absolute_uri(obj.file.url) if request else obj.file.url
        except Exception:
            return obj.file.url if obj.file else None


class CaseSafetySerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseSafety
        fields = [
            "id", "case", "immediate_danger", "shelter_needed", "medical_needed",
            "legal_aid_needed", "counselling_needed", "police_report_needed", "other_needs",
        ]
        read_only_fields = ["id", "case"]


class CaseReferralSerializer(serializers.ModelSerializer):
    referred_to_name = serializers.CharField(source="referred_to.name", read_only=True, default=None)
    requested_by_email = serializers.CharField(source="requested_by.email", read_only=True, default=None)

    class Meta:
        model = CaseReferral
        fields = [
            "id", "case", "referred_to", "referred_to_name", "referral_type", "status",
            "notes", "responded_at", "outcome_notes", "requested_by", "requested_by_email", "created_at",
        ]
        read_only_fields = ["id", "referred_to_name", "requested_by_email", "created_at"]


class CaseSerializer(serializers.ModelSerializer):
    survivor_email = serializers.CharField(source="survivor.email", read_only=True, default=None)
    survivor_name = serializers.CharField(source="survivor.full_name", read_only=True, default=None)
    assigned_officer_email = serializers.CharField(source="assigned_officer.email", read_only=True, default=None)
    assigned_officer_name = serializers.CharField(source="assigned_officer.full_name", read_only=True, default=None)
    updates_count = serializers.IntegerField(source="updates.count", read_only=True)
    documents_count = serializers.IntegerField(source="documents.count", read_only=True)

    class Meta:
        model = Case
        fields = [
            "id", "case_number", "status", "type", "severity", "title", "description",
            "survivor", "survivor_email", "survivor_name",
            "assigned_officer", "assigned_officer_email", "assigned_officer_name",
            "settlement_zone", "location_detail", "is_anonymous", "incident_at",
            "closed_at", "created_at", "updated_at", "updates_count", "documents_count",
        ]
        read_only_fields = [
            "id", "case_number", "closed_at", "created_at", "updated_at",
            "survivor_email", "survivor_name", "assigned_officer_email", "assigned_officer_name",
            "updates_count", "documents_count",
        ]


class CaseIntakeSerializer(serializers.ModelSerializer):
    """Used for the public multi-step intake form."""

    needs = serializers.DictField(child=serializers.BooleanField(), required=False, write_only=True)
    contact_preference = serializers.CharField(required=False, allow_blank=True)
    safe_contact = serializers.CharField(required=False, allow_blank=True)
    best_contact_time = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Case
        fields = [
            "id", "case_number", "type", "severity", "title", "description",
            "settlement_zone", "location_detail", "is_anonymous", "incident_at",
            "needs", "contact_preference", "safe_contact", "best_contact_time",
            "status", "created_at",
        ]
        read_only_fields = ["id", "case_number", "status", "created_at"]

    def create(self, validated_data):
        needs = validated_data.pop("needs", {})
        contact_pref = validated_data.pop("contact_preference", "")
        safe_contact = validated_data.pop("safe_contact", "")
        best_time = validated_data.pop("best_contact_time", "")

        is_anon = validated_data.get("is_anonymous", False)
        request = self.context.get("request")
        survivor = None if is_anon else (request.user if request and request.user.is_authenticated else None)

        # Set survivor to None for anonymous - they track via token
        validated_data["survivor"] = survivor
        case = Case.objects.create(**validated_data)

        # safety flags from needs
        CaseSafety.objects.create(
            case=case,
            immediate_danger=bool(needs.get("immediate_danger")),
            shelter_needed=bool(needs.get("shelter")),
            medical_needed=bool(needs.get("medical")),
            legal_aid_needed=bool(needs.get("legal_aid")),
            counselling_needed=bool(needs.get("counselling")),
            police_report_needed=bool(needs.get("police_report")),
            other_needs=", ".join(k for k, v in needs.items() if v and k not in {
                "immediate_danger", "shelter", "medical", "legal_aid", "counselling", "police_report"
            }),
        )

        # Initial note with contact preferences
        if any([contact_pref, safe_contact, best_time]):
            meta = {"contact_preference": contact_pref, "best_time": best_time, "safe_contact": safe_contact}
            CaseUpdate.objects.create(
                case=case, author=survivor, note="Contact preferences captured.",
                update_type="note", metadata=meta,
            )

        # Issue tracking token for anonymous reporters
        tracking_token = None
        if case.is_anonymous:
            tracking_token = case.assign_tracking_token()
            case._tracking_token = tracking_token

        # Trigger Celery confirmation
        from .tasks import send_case_intake_confirmation
        send_case_intake_confirmation.delay(case.id)
        return case

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if getattr(instance, "_tracking_token", None):
            data["tracking_token"] = instance._tracking_token
        return data
