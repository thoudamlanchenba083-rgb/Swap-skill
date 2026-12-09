from datetime import date

from rest_framework import serializers

from .models import StudentProfile
from .validators import validate_timezone


class PublicProfileSerializer(serializers.ModelSerializer):
    """Fields safe to show to other students (FR-02.3)."""

    class Meta:
        model = StudentProfile
        fields = (
            "id",
            "full_name",
            "college_name",
            "department",
            "graduation_year",
            "bio",
            "avatar_url",
            "avg_rating",
            "review_count",
        )
        read_only_fields = fields


class OwnProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)
    is_verified = serializers.BooleanField(source="user.is_verified", read_only=True)
    timezone = serializers.CharField(max_length=64, required=False)

    class Meta:
        model = StudentProfile
        fields = (
            "id",
            "email",
            "role",
            "is_verified",
            "full_name",
            "college_name",
            "department",
            "graduation_year",
            "bio",
            "avatar_url",
            "college_preference",
            "timezone",
            "avg_rating",
            "review_count",
            "onboarding_completed",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "avatar_url",
            "avg_rating",
            "review_count",
            "created_at",
            "updated_at",
        )

    def validate_full_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value

    def validate_graduation_year(self, value):
        if value is not None and not (2000 <= value <= date.today().year + 8):
            raise serializers.ValidationError("Enter a realistic graduation year.")
        return value

    def validate_timezone(self, value):
        return validate_timezone(value)


class AvatarUploadSerializer(serializers.Serializer):
    avatar = serializers.ImageField(write_only=True)  # schema only; validated in validators
