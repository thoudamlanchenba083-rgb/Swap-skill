from rest_framework import serializers

from apps.profiles.models import StudentProfile
from apps.skills.models import SkillType


class DiscoverQuerySerializer(serializers.Serializer):
    q = serializers.CharField(required=False, allow_blank=True, max_length=100, default="")
    category = serializers.CharField(required=False, allow_blank=True, default="")
    proficiency_min = serializers.IntegerField(required=False, min_value=1, max_value=5)
    college = serializers.CharField(required=False, allow_blank=True, default="")
    skill_type = serializers.ChoiceField(choices=SkillType.choices, default=SkillType.OFFERED)
    sort = serializers.ChoiceField(choices=["relevance", "rating"], default="relevance")


class DiscoverSkillSerializer(serializers.Serializer):
    skill_id = serializers.UUIDField(source="skill.id")
    name = serializers.CharField(source="skill.name")
    category = serializers.CharField(source="skill.category.name", default=None)
    skill_type = serializers.CharField()
    proficiency_level = serializers.IntegerField()
    teaching_experience = serializers.CharField()
    learning_objective = serializers.CharField()


class DiscoverStudentSerializer(serializers.ModelSerializer):
    """Public fields only: no email, preferences or account flags (FR-02.3)."""

    id = serializers.UUIDField(source="user_id")
    skills = DiscoverSkillSerializer(source="user.discover_skills", many=True)

    class Meta:
        model = StudentProfile
        fields = [
            "id",
            "full_name",
            "college_name",
            "department",
            "graduation_year",
            "bio",
            "avatar_url",
            "avg_rating",
            "review_count",
            "skills",
        ]
