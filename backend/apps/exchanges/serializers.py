"""Serializers for the exchange request API (Phase 6)."""

from rest_framework import serializers

from . import services
from .models import ExchangeRequest, ExchangeRequestSkill


class RequestSkillInputSerializer(serializers.Serializer):
    skill_id = serializers.UUIDField()
    direction = serializers.ChoiceField(choices=ExchangeRequestSkill.Direction.choices)


class CreateRequestSerializer(serializers.Serializer):
    receiver_id = serializers.UUIDField()
    message = serializers.CharField(required=False, allow_blank=True, max_length=1000, default="")
    exchange_request_skills = RequestSkillInputSerializer(many=True, allow_empty=False)


class RequestActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=services.ACTIONS)


class RequestListQuerySerializer(serializers.Serializer):
    box = serializers.ChoiceField(choices=["sent", "received"], required=False)
    status = serializers.ChoiceField(choices=ExchangeRequest.Status.choices, required=False)


class ParticipantSerializer(serializers.Serializer):
    """Public summary of a participant (no email or account flags)."""

    id = serializers.UUIDField()
    full_name = serializers.SerializerMethodField()
    college_name = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()

    def _profile(self, user):
        return getattr(user, "profile", None)

    def get_full_name(self, user) -> str:
        profile = self._profile(user)
        return profile.full_name if profile else ""

    def get_college_name(self, user) -> str:
        profile = self._profile(user)
        return profile.college_name if profile else ""

    def get_avatar_url(self, user) -> str:
        profile = self._profile(user)
        return profile.avatar_url if profile else ""


class RequestSkillSerializer(serializers.Serializer):
    skill_id = serializers.UUIDField(source="skill.id")
    skill_name = serializers.CharField(source="skill.name")
    direction = serializers.CharField()


class RequestSerializer(serializers.ModelSerializer):
    sender = ParticipantSerializer(read_only=True)
    receiver = ParticipantSerializer(read_only=True)
    exchange_request_skills = RequestSkillSerializer(
        source="request_skills", many=True, read_only=True
    )

    class Meta:
        model = ExchangeRequest
        fields = (
            "id",
            "sender",
            "receiver",
            "status",
            "message",
            "exchange_request_skills",
            "responded_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields
