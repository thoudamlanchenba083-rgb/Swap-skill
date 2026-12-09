"""Skills models: SkillCategory, Skill, StudentSkill."""

import uuid

from django.conf import settings
from django.db import models


class SkillCategory(models.Model):
    """Administrator-managed categories for grouping skills."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "skill_categories"
        verbose_name_plural = "skill categories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Skill(models.Model):
    """Canonical skill entry with case-insensitive uniqueness."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.PROTECT,
        related_name="skills",
    )
    name = models.CharField(max_length=120)
    normalized_name = models.CharField(max_length=120, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "skills"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["category", "normalized_name"], name="idx_skills_cat_norm"),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if self.name:
            self.name = " ".join(self.name.split())
            self.normalized_name = self.name.lower()
        super().save(*args, **kwargs)


class StudentSkill(models.Model):
    """Skill offered or wanted by a student, with proficiency and context."""

    class SkillType(models.TextChoices):
        OFFERED = "offered", "Offered"
        WANTED = "wanted", "Wanted"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_skills",
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.PROTECT,
        related_name="student_entries",
    )
    skill_type = models.CharField(max_length=16, choices=SkillType.choices, db_index=True)
    proficiency_level = models.PositiveSmallIntegerField(default=3)
    teaching_experience = models.TextField(blank=True, default="")
    learning_objective = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_skills"
        constraints = [
            models.UniqueConstraint(
                fields=["student", "skill", "skill_type"],
                name="uq_student_skill_type",
            ),
            models.CheckConstraint(
                condition=models.Q(skill_type__in=["offered", "wanted"]),
                name="chk_student_skill_type_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(proficiency_level__gte=1, proficiency_level__lte=5),
                name="chk_student_skill_prof_bounds",
            ),
        ]
        indexes = [
            models.Index(
                fields=["skill_type", "skill", "student"], name="idx_ss_type_skill_student"
            ),
            models.Index(fields=["student", "skill_type"], name="idx_ss_student_type"),
        ]

    def __str__(self) -> str:
        return f"{self.student.email} - {self.skill.name} ({self.skill_type})"
