from rest_framework import serializers


class FactorSerializer(serializers.Serializer):
    value = serializers.FloatField()
    weight = serializers.FloatField()
    contribution = serializers.FloatField()


class SkillCompatibilitySerializer(FactorSerializer):
    forward = serializers.FloatField()
    reverse = serializers.FloatField()


class BreakdownSerializer(serializers.Serializer):
    skill_compatibility = SkillCompatibilitySerializer()
    availability = FactorSerializer()
    proficiency = FactorSerializer()
    college = FactorSerializer()
    rating = FactorSerializer()


class MatchedSkillsSerializer(serializers.Serializer):
    they_teach_you = serializers.ListField(child=serializers.CharField())
    you_teach_them = serializers.ListField(child=serializers.CharField())


class MatchProfileSerializer(serializers.Serializer):
    """Public profile summary only (no email, preferences or account flags)."""

    full_name = serializers.CharField()
    college_name = serializers.CharField()
    department = serializers.CharField()
    avatar_url = serializers.CharField()
    avg_rating = serializers.FloatField()
    review_count = serializers.IntegerField()


class MatchSerializer(serializers.Serializer):
    student_id = serializers.UUIDField()
    score = serializers.FloatField()
    match_type = serializers.ChoiceField(choices=["reciprocal", "one_way"])
    profile = MatchProfileSerializer()
    breakdown = BreakdownSerializer()
    matched_skills = MatchedSkillsSerializer()


class MatchQuerySerializer(serializers.Serializer):
    skill = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        default="",
        help_text="Skill UUID or name; limits matches to that skill.",
    )
