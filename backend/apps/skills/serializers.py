from rest_framework import serializers

from . import services
from .models import Skill, SkillCategory, SkillType, StudentSkill


class SkillCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillCategory
        fields = ["id", "name", "slug", "description"]


class SkillSerializer(serializers.ModelSerializer):
    category = SkillCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=SkillCategory.objects.filter(is_active=True),
        source="category",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Skill
        fields = ["id", "name", "normalized_name", "description", "category", "category_id"]
        read_only_fields = ["id", "normalized_name"]


class StudentSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)
    # Write-only inputs for create: send skill_id OR skill_name (+ optional category_id).
    skill_id = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(), source="skill_ref", write_only=True, required=False
    )
    skill_name = serializers.CharField(write_only=True, required=False, max_length=100)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=SkillCategory.objects.filter(is_active=True),
        write_only=True,
        required=False,
        allow_null=True,
    )
    skill_type = serializers.ChoiceField(choices=SkillType.choices)
    proficiency_level = serializers.IntegerField(min_value=1, max_value=5, default=3)

    class Meta:
        model = StudentSkill
        fields = [
            "id",
            "skill",
            "skill_id",
            "skill_name",
            "category_id",
            "skill_type",
            "proficiency_level",
            "teaching_experience",
            "learning_objective",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs):
        if self.instance is None:  # create
            has_id, has_name = "skill_ref" in attrs, "skill_name" in attrs
            if has_id == has_name:
                raise serializers.ValidationError("Provide exactly one of skill_id or skill_name.")
        else:  # update: skill and type are immutable (delete + re-add instead)
            for locked in ("skill_ref", "skill_name", "skill_type", "category_id"):
                attrs.pop(locked, None)
            offered = self.instance.skill_type == SkillType.OFFERED
            if offered and attrs.get("learning_objective"):
                raise serializers.ValidationError(
                    {"learning_objective": "Only valid for wanted skills."}
                )
            if not offered and attrs.get("teaching_experience"):
                raise serializers.ValidationError(
                    {"teaching_experience": "Only valid for offered skills."}
                )
        return attrs

    def create(self, validated_data):
        skill = validated_data.pop("skill_ref", None)
        if skill is None:
            skill, _ = services.get_or_create_skill(
                validated_data.pop("skill_name"), validated_data.get("category_id")
            )
        validated_data.pop("skill_name", None)
        validated_data.pop("category_id", None)
        return services.add_student_skill(
            self.context["request"].user, skill=skill, **validated_data
        )
