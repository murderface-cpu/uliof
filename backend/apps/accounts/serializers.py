"""User, profile, role, audit, anonymous session serializers."""
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    AnonymousSession,
    AuditLog,
    Role,
    User,
    UserProfile,
)


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "name", "description"]


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["avatar", "bio", "organisation", "title"]


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    password = serializers.CharField(write_only=True, required=False, validators=[validate_password])

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "preferred_language",
            "settlement_zone",
            "role",
            "is_anonymous_reporter",
            "mfa_enabled",
            "is_active",
            "is_staff",
            "last_login_ip",
            "terms_accepted_at",
            "privacy_accepted_at",
            "created_at",
            "updated_at",
            "profile",
            "password",
        ]
        read_only_fields = [
            "id",
            "is_staff",
            "is_active",
            "mfa_enabled",
            "last_login_ip",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password", None) or validated_data.pop("temp_password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        UserProfile.objects.get_or_create(user=user)
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    accept_terms = serializers.BooleanField(write_only=True)
    accept_privacy = serializers.BooleanField(write_only=True)

    class Meta:
        model = User
        fields = [
            "email",
            "password",
            "password_confirm",
            "full_name",
            "phone",
            "preferred_language",
            "settlement_zone",
            "accept_terms",
            "accept_privacy",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        if not attrs.get("accept_terms"):
            raise serializers.ValidationError({"accept_terms": "You must accept the terms of service."})
        if not attrs.get("accept_privacy"):
            raise serializers.ValidationError({"accept_privacy": "You must accept the privacy policy."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        validated_data.pop("accept_terms")
        validated_data.pop("accept_privacy")
        password = validated_data.pop("password")
        accept_ts = timezone.now()
        user = User(
            **validated_data,
            role="public",
            terms_accepted_at=accept_ts,
            privacy_accepted_at=accept_ts,
        )
        user.set_password(password)
        user.save()
        UserProfile.objects.get_or_create(user=user)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class MFALoginSerializer(serializers.Serializer):
    """MFA verify step uses the email + 6-digit TOTP code."""

    email = serializers.EmailField()
    code = serializers.CharField(min_length=6, max_length=6)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(validators=[validate_password])
    password_confirm = serializers.CharField()

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs


class MFAEnableSerializer(serializers.Serializer):
    code = serializers.CharField(min_length=6, max_length=6)


class AnonymousSessionCreateSerializer(serializers.Serializer):
    """No fields — token is created server-side."""


class AnonymousSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnonymousSession
        fields = ["id", "expires_at", "is_active", "created_at"]
        read_only_fields = fields


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True, default=None)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user_email",
            "action",
            "target_model",
            "target_id",
            "metadata",
            "ip_address",
            "user_agent",
            "timestamp",
        ]
        read_only_fields = fields


def issue_tokens_for(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    }
