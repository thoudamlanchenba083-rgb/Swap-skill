"""Discovery search (FR-04.x). One main query + one prefetch, regardless of page size."""

from __future__ import annotations

from django.db import connection
from django.db.models import Case, Exists, IntegerField, OuterRef, Prefetch, Q, QuerySet, When

from apps.profiles.models import StudentProfile
from apps.skills.models import Skill, StudentSkill
from apps.skills.services import normalize_skill_name, resolve_category

RELEVANCE = "relevance"
RATING = "rating"


def get_blocked_user_ids(user) -> set:
    """Hook for Track 1's moderation app. Until `apps.moderation.services.get_blocked_user_ids`
    exists, nobody is blocked. Contract: return ids blocked by OR blocking `user` (mutual)."""
    try:
        from apps.moderation.services import get_blocked_user_ids as impl
    except ImportError:
        return set()
    return set(impl(user))


def _trigrams(text: str) -> set[str]:
    padded = f"  {text} "
    return {padded[i : i + 3] for i in range(max(0, len(padded) - 2))}


def _trigram_similar_skill_ids(q: str, threshold: float = 0.3) -> list:
    q_trigrams = _trigrams(q)
    if not q_trigrams:
        return []
    matched = []
    for skill_id, norm_name in Skill.objects.values_list("id", "normalized_name"):
        s_trigrams = _trigrams(norm_name)
        union = len(q_trigrams | s_trigrams)
        if union and (len(q_trigrams & s_trigrams) / union) >= threshold:
            matched.append(skill_id)
    return matched


def _skill_name_match(q: str) -> Q:
    # substring OR trigram similarity (typo tolerance, e.g. "pyton" -> "python")
    if connection.vendor == "postgresql":
        return Q(skill__normalized_name__contains=q) | Q(skill__normalized_name__trigram_similar=q)
    return Q(skill__normalized_name__contains=q) | Q(skill_id__in=_trigram_similar_skill_ids(q))


def discover_students(
    requester,
    *,
    q: str = "",
    category: str | None = None,
    proficiency_min: int | None = None,
    college: str = "",
    skill_type: str = "offered",
    sort: str = RELEVANCE,
) -> QuerySet[StudentProfile]:
    nq = normalize_skill_name(q)

    skills = StudentSkill.objects.filter(skill_type=skill_type)
    if category:
        skills = skills.filter(skill__category=resolve_category(category))
    if proficiency_min:
        skills = skills.filter(proficiency_level__gte=proficiency_min)

    own = skills.filter(student=OuterRef("user_id"))

    profiles = (
        StudentProfile.objects.filter(
            user__is_active=True, user__is_verified=True, user__role="student"
        )
        .exclude(user=requester)
        .exclude(user_id__in=get_blocked_user_ids(requester))
        .select_related("user")
    )
    if college:
        profiles = profiles.filter(college_name__iexact=college.strip())

    if nq:
        skill_hit = Exists(own.filter(_skill_name_match(nq)))
        if connection.vendor == "postgresql":
            name_hit = Q(full_name__icontains=q.strip()) | Q(full_name__trigram_similar=q.strip())
        else:
            name_hit = Q(full_name__icontains=q.strip())
        # A name match still requires the student to have a skill that satisfies the filters.
        profiles = profiles.filter(Q(skill_hit) | (Q(name_hit) & Q(Exists(own))))
        profiles = profiles.annotate(
            relevance=Case(
                When(Exists(own.filter(skill__normalized_name=nq)), then=4),
                When(Exists(own.filter(skill__normalized_name__startswith=nq)), then=3),
                When(skill_hit, then=2),
                default=1,
                output_field=IntegerField(),
            )
        )
        order = ["-relevance", "-avg_rating", "-review_count", "full_name", "id"]
    else:
        profiles = profiles.filter(Exists(own))
        order = ["-avg_rating", "-review_count", "full_name", "id"]

    if sort == RATING:
        order = ["-avg_rating", "-review_count", "full_name", "id"]

    return profiles.order_by(*order).prefetch_related(
        Prefetch(
            "user__student_skills",
            queryset=skills.select_related("skill", "skill__category").order_by(
                "-proficiency_level", "skill__name"
            ),
            to_attr="discover_skills",
        )
    )
