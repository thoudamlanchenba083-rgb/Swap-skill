"""Business logic for the skills app. Views stay thin; other apps import from here only."""

from __future__ import annotations

import uuid

from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from rest_framework.exceptions import ValidationError

from .models import Skill, SkillCategory, SkillType, StudentSkill


def normalize_skill_name(name: str) -> str:
    """'  Python  ' / 'PYTHON' / 'python' -> 'python'."""
    return " ".join((name or "").split()).lower()


def resolve_category(value) -> SkillCategory | None:
    """Accept a category UUID or slug; only active categories are usable."""
    if not value:
        return None
    qs = SkillCategory.objects.filter(is_active=True)
    try:
        return qs.get(id=uuid.UUID(str(value)))
    except ValueError:  # not a UUID -> treat as slug
        pass
    except SkillCategory.DoesNotExist as err:
        raise ValidationError({"category": "Unknown or inactive category."}) from err
    try:
        return qs.get(slug=str(value))
    except SkillCategory.DoesNotExist as err:
        raise ValidationError({"category": "Unknown or inactive category."}) from err


def get_or_create_skill(name: str, category: SkillCategory | None = None) -> tuple[Skill, bool]:
    """Case-insensitive get-or-create. Race-safe via the unique normalized_name."""
    normalized = normalize_skill_name(name)
    if not normalized:
        raise ValidationError({"skill_name": "Skill name cannot be blank."})
    existing = Skill.objects.filter(normalized_name=normalized).first()
    if existing:
        return existing, False
    try:
        with transaction.atomic():
            return Skill.objects.create(name=name, category=category), True
    except IntegrityError:
        return Skill.objects.get(normalized_name=normalized), False


def list_skills(q: str | None = None, category: str | None = None) -> QuerySet[Skill]:
    qs = Skill.objects.select_related("category")
    if q:
        qs = qs.filter(normalized_name__contains=normalize_skill_name(q))
    if category:
        cat = resolve_category(category)
        qs = qs.filter(category=cat)
    return qs.order_by("name")


def add_student_skill(
    student,
    *,
    skill: Skill,
    skill_type: str,
    proficiency_level: int = 3,
    teaching_experience: str = "",
    learning_objective: str = "",
) -> StudentSkill:
    if skill_type == SkillType.OFFERED and learning_objective:
        raise ValidationError({"learning_objective": "Only valid for wanted skills."})
    if skill_type == SkillType.WANTED and teaching_experience:
        raise ValidationError({"teaching_experience": "Only valid for offered skills."})
    try:
        with transaction.atomic():
            return StudentSkill.objects.create(
                student=student,
                skill=skill,
                skill_type=skill_type,
                proficiency_level=proficiency_level,
                teaching_experience=teaching_experience,
                learning_objective=learning_objective,
            )
    except IntegrityError as err:
        raise ValidationError(
            {"skill": f"You already have this skill listed as {skill_type}."}
        ) from err
