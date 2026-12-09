import uuid

from django.conf import settings
from django.contrib.postgres.indexes import GinIndex
from django.db import models
from django.db.models import Q


class SkillCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "skill_categories"
        ordering = ["name"]
        verbose_name_plural = "skill categories"

    def __str__(self):
        return self.name


class Skill(models.Model):
    """Canonical skill. `normalized_name` is lower-cased/whitespace-collapsed and unique, so
    "python", "Python" and " PYTHON " are the same row (FR-03.2)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        SkillCategory, null=True, blank=True, on_delete=models.SET_NULL, related_name="skills"
    )
    name = models.CharField(max_length=100)
    normalized_name = models.CharField(max_length=100, unique=True, editable=False)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "skills"
        ordering = ["name"]
        indexes = [
            GinIndex(
                name="skills_norm_name_trgm",
                fields=["normalized_name"],
                opclasses=["gin_trgm_ops"],
            ),
        ]

    def save(self, *args, **kwargs):
        from .services import normalize_skill_name

        self.name = " ".join(self.name.split())
        self.normalized_name = normalize_skill_name(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class SkillType(models.TextChoices):
    OFFERED = "offered", "Offered"
    WANTED = "wanted", "Wanted"


class StudentSkill(models.Model):
    SkillType = SkillType  # nested alias: Phase 3 (seed_data, tests) uses StudentSkill.SkillType

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_skills"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="student_skills")
    skill_type = models.CharField(max_length=10, choices=SkillType.choices)
    proficiency_level = models.PositiveSmallIntegerField(default=3)
    teaching_experience = models.TextField(blank=True)
    learning_objective = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_skills"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "skill", "skill_type"], name="uniq_student_skill_type"
            ),
            models.CheckConstraint(
                condition=Q(proficiency_level__gte=1) & Q(proficiency_level__lte=5),
                name="student_skill_proficiency_1_5",
            ),
        ]
        indexes = [
            models.Index(fields=["skill", "skill_type"], name="ss_skill_type_idx"),
            models.Index(fields=["student", "skill_type"], name="ss_student_type_idx"),
        ]

    def __str__(self):
        return f"{self.student_id} {self.skill_type} {self.skill_id}"
