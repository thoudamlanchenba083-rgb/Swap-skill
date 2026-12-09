"""Matching engine (Module 05, Phase 5). Spec: docs/MATCHING_SPEC.md.

    M = 0.50*S + 0.20*A + 0.15*P + 0.10*C + 0.05*R

Layout:
  * Pure factor functions (no DB, no Django) -- unit-testable in isolation.
  * `compute_match` combines them for two in-memory `StudentSnapshot`s.
  * `get_match_score(a, b)` is the cross-app contract (Tracks 3 and 4 call it).
  * `get_matches(user, skill=None)` is the ranked list behind GET /matches/. It uses a fixed
    number of queries regardless of how many candidates there are (no per-student loops), and
    caches the ranked list per user (see "Caching").
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field

from django.core.cache import cache

# --------------------------------------------------------------------------- constants

WEIGHTS = {"S": 0.50, "A": 0.20, "P": 0.15, "C": 0.10, "R": 0.05}
NEUTRAL_COLLEGE = 50.0  # different college, but the student has no restriction
NEUTRAL_RATING = 50.0  # student has no reviews yet
PROFICIENCY_PENALTY_PER_LEVEL = 25.0

RECIPROCAL = "reciprocal"
ONE_WAY = "one_way"
NO_MATCH = "none"

CACHE_TTL_SECONDS = 300


# ------------------------------------------------------------------ pure factor functions


def _pct(part: int, whole: int) -> float:
    return part / whole * 100.0 if whole else 0.0


def skill_compatibility(
    wanted_a: set, offered_a: set, wanted_b: set, offered_b: set
) -> tuple[float, float, float]:
    """Factor S. Returns (S, forward, reverse), each in 0..100.

    forward = share of A's wanted skills that B offers; reverse = share of B's wanted skills
    that A offers; S is their mean. A full reciprocal match scores 100; a one-way match is
    at most 50.
    """
    forward = _pct(len(wanted_a & offered_b), len(wanted_a))
    reverse = _pct(len(wanted_b & offered_a), len(wanted_b))
    return (forward + reverse) / 2.0, forward, reverse


def proficiency_pair_score(teacher_level: int, learner_target: int) -> float:
    """100 if the teacher meets the learner's target; minus 25 per level short (floor 0)."""
    if teacher_level >= learner_target:
        return 100.0
    return max(0.0, 100.0 - PROFICIENCY_PENALTY_PER_LEVEL * (learner_target - teacher_level))


def proficiency_suitability(
    wanted_a: Mapping, offered_a: Mapping, wanted_b: Mapping, offered_b: Mapping
) -> float:
    """Factor P: mean pair score over every skill one side can teach the other.

    Each argument maps skill_id -> proficiency level. Offered levels are teacher mastery;
    wanted levels are the learner's target. 0 when nothing is taught in either direction.
    """
    scores = [
        proficiency_pair_score(offered_b[s], wanted_a[s])
        for s in wanted_a.keys() & offered_b.keys()
    ]
    scores += [
        proficiency_pair_score(offered_a[s], wanted_b[s])
        for s in wanted_b.keys() & offered_a.keys()
    ]
    return sum(scores) / len(scores) if scores else 0.0


def _norm_college(name: str | None) -> str:
    return " ".join((name or "").split()).casefold()


def college_score(college_a: str | None, college_preference_a: str, college_b: str | None) -> float:
    """Factor C, from A's point of view. Blank college names never count as 'same'."""
    a, b = _norm_college(college_a), _norm_college(college_b)
    if a and a == b:
        return 100.0
    return NEUTRAL_COLLEGE if college_preference_a == "any" else 0.0


def rating_score(avg_rating: float, review_count: int) -> float:
    """Factor R: B's average rating on a 0..100 scale; neutral when B has no reviews."""
    if review_count <= 0:
        return NEUTRAL_RATING
    return min(100.0, max(0.0, float(avg_rating) / 5.0 * 100.0))


def combine_factors(s: float, a: float, p: float, c: float, r: float) -> float:
    """Weighted total M, rounded to 2 decimals."""
    total = (
        WEIGHTS["S"] * s + WEIGHTS["A"] * a + WEIGHTS["P"] * p + WEIGHTS["C"] * c + WEIGHTS["R"] * r
    )
    return round(total, 2)


def classify(wanted_a: set, offered_a: set, wanted_b: set, offered_b: set) -> str:
    """reciprocal: both can teach each other; one_way: only B can teach A; else none."""
    if not (wanted_a & offered_b):
        return NO_MATCH
    return RECIPROCAL if (wanted_b & offered_a) else ONE_WAY


def sort_key(match: dict):
    """Reciprocal first, then score desc, then rating desc, review count desc, id asc."""
    return (
        0 if match["match_type"] == RECIPROCAL else 1,
        -match["score"],
        -match["profile"]["avg_rating"],
        -match["profile"]["review_count"],
        match["student_id"],
    )


# -------------------------------------------------------------------- in-memory snapshot


@dataclass
class StudentSnapshot:
    """Everything the factor functions need about one student, as plain data."""

    id: uuid.UUID
    full_name: str = ""
    college_name: str = ""
    department: str = ""
    avatar_url: str = ""
    college_preference: str = "any"
    avg_rating: float = 0.0
    review_count: int = 0
    offered: dict = field(default_factory=dict)  # skill_id -> proficiency level
    wanted: dict = field(default_factory=dict)  # skill_id -> target level
    skill_names: dict = field(default_factory=dict)  # skill_id -> display name


def compute_match(a: StudentSnapshot, b: StudentSnapshot, availability: float) -> dict:
    """Score B as a match for A. `availability` is factor A (0..100), supplied by the caller
    because it comes from the scheduling app."""
    wa, oa, wb, ob = set(a.wanted), set(a.offered), set(b.wanted), set(b.offered)
    s, forward, reverse = skill_compatibility(wa, oa, wb, ob)
    p = proficiency_suitability(a.wanted, a.offered, b.wanted, b.offered)
    c = college_score(a.college_name, a.college_preference, b.college_name)
    r = rating_score(b.avg_rating, b.review_count)
    a_factor = min(100.0, max(0.0, float(availability)))

    names = {**a.skill_names, **b.skill_names}
    teaches_you = sorted(names[i] for i in wa & ob)
    wants_from_you = sorted(names[i] for i in wb & oa)

    def factor(key, value):
        return {
            "value": round(value, 2),
            "weight": WEIGHTS[key],
            "contribution": round(WEIGHTS[key] * value, 2),
        }

    return {
        "student_id": str(b.id),
        "score": combine_factors(s, a_factor, p, c, r),
        "match_type": classify(wa, oa, wb, ob),
        "breakdown": {
            "skill_compatibility": {
                **factor("S", s),
                "forward": round(forward, 2),
                "reverse": round(reverse, 2),
            },
            "availability": factor("A", a_factor),
            "proficiency": factor("P", p),
            "college": factor("C", c),
            "rating": factor("R", r),
        },
        "matched_skills": {"they_teach_you": teaches_you, "you_teach_them": wants_from_you},
        "profile": {
            "full_name": b.full_name,
            "college_name": b.college_name,
            "department": b.department,
            "avatar_url": b.avatar_url,
            "avg_rating": float(b.avg_rating),
            "review_count": b.review_count,
        },
    }


# ------------------------------------------------------------------------ DB-backed layer


def _availability(user_a, user_b) -> float:
    # Cross-app contract (Track 3). Stub returns 100.0 until Phase 7.
    from apps.scheduling.services import get_availability_overlap

    return get_availability_overlap(user_a, user_b)


def _blocked_ids(user) -> set:
    """Ids blocked by OR blocking `user`. Uses Track 1's service when it exists, otherwise
    reads the user_blocks table directly (same contract as discovery's hook)."""
    try:
        from apps.moderation.services import get_blocked_user_ids

        return set(get_blocked_user_ids(user))
    except ImportError:
        pass
    from django.db.models import Q

    from apps.moderation.models import UserBlock

    ids = set()
    pairs = UserBlock.objects.filter(Q(blocker=user) | Q(blocked=user)).values_list(
        "blocker_id", "blocked_id"
    )
    for blocker, blocked in pairs:
        ids.update((blocker, blocked))
    ids.discard(user.id)
    return ids


def _snapshots(users_by_id: dict, profiles: dict, skills) -> dict:
    snaps = {}
    for uid in users_by_id:
        p = profiles.get(uid)
        snaps[uid] = StudentSnapshot(
            id=uid,
            full_name=getattr(p, "full_name", ""),
            college_name=getattr(p, "college_name", ""),
            department=getattr(p, "department", ""),
            avatar_url=getattr(p, "avatar_url", ""),
            college_preference=getattr(p, "college_preference", "any"),
            avg_rating=float(getattr(p, "avg_rating", 0) or 0),
            review_count=getattr(p, "review_count", 0) or 0,
        )
    for ss in skills:
        snap = snaps.get(ss.student_id)
        if snap is None:
            continue
        target = snap.offered if ss.skill_type == "offered" else snap.wanted
        target[ss.skill_id] = ss.proficiency_level
        snap.skill_names[ss.skill_id] = ss.skill.name
    return snaps


def _load_snapshots(users: list) -> dict:
    """Two queries for any number of users: profiles, then skills."""
    from apps.profiles.models import StudentProfile
    from apps.skills.models import StudentSkill

    ids = {u.id: u for u in users}
    profiles = {p.user_id: p for p in StudentProfile.objects.filter(user_id__in=ids)}
    skills = StudentSkill.objects.filter(student_id__in=ids).select_related("skill")
    return _snapshots(ids, profiles, skills)


def get_match_score(student_a, student_b) -> dict:
    """Cross-app contract: compatibility of `student_b` for `student_a`.

    Returns the same dict shape as one entry of GET /matches/ (score, match_type, breakdown,
    ...). `match_type` is "none" when B teaches nothing A wants. Accepts User instances.
    Does not apply candidate-eligibility rules (blocks, verified); use get_matches for that.
    """
    snaps = _load_snapshots([student_a, student_b])
    return compute_match(
        snaps[student_a.id], snaps[student_b.id], _availability(student_a, student_b)
    )


def resolve_skill_filter(value: str | None):
    """?skill= accepts a skill UUID or a name. Returns a Skill or None (unknown)."""
    from apps.skills.models import Skill
    from apps.skills.services import normalize_skill_name

    if not value:
        return None
    try:
        return Skill.objects.filter(id=uuid.UUID(str(value))).first()
    except ValueError:
        return Skill.objects.filter(normalized_name=normalize_skill_name(value)).first()


def _rank_matches(user, skill_id=None) -> list[dict]:
    """Uncached ranking. Query count is constant: requester profile+skills (2), blocks (<=2),
    candidate ids (1), candidate users+profiles (1), candidate skills (1)."""
    from apps.accounts.models import User
    from apps.skills.models import StudentSkill

    me = _load_snapshots([user])[user.id]
    wanted = set(me.wanted)
    if skill_id is not None:
        wanted &= {skill_id}
    if not wanted:
        return []

    excluded = _blocked_ids(user) | {user.id}
    candidate_ids = set(
        StudentSkill.objects.filter(skill_type="offered", skill_id__in=wanted)
        .exclude(student_id__in=excluded)
        .values_list("student_id", flat=True)
    )
    if not candidate_ids:
        return []

    candidates = list(
        User.objects.filter(
            id__in=candidate_ids, is_active=True, is_verified=True, role="student"
        ).select_related("profile")
    )

    profiles = {u.id: u.profile for u in candidates if hasattr(u, "profile")}
    skills = StudentSkill.objects.filter(student_id__in=[u.id for u in candidates]).select_related(
        "skill"
    )
    snaps = _snapshots({u.id: u for u in candidates}, profiles, skills)

    matches = [compute_match(me, snaps[u.id], _availability(user, u)) for u in candidates]
    matches = [m for m in matches if m["match_type"] != NO_MATCH]
    matches.sort(key=sort_key)
    return matches


# ---------------------------------------------------------------------------------- caching
# Key: matches:user:<id>:v<version>:skill:<filter|all>. Invalidating a user means bumping
# their version, which orphans every skill-filter variant at once (they expire via TTL).
# The version is a nanosecond timestamp, so if the version key itself is evicted, a fresh
# version is generated and stale entries can never be revived.


def _version_key(user_id) -> str:
    return f"matches:ver:{user_id}"


def _current_version(user_id) -> int:
    key = _version_key(user_id)
    version = cache.get(key)
    if version is None:
        cache.add(key, time.time_ns(), timeout=None)
        version = cache.get(key)
    return version


def invalidate_matches(user_id) -> None:
    cache.set(_version_key(user_id), time.time_ns(), timeout=None)


def _cache_key(user_id, skill_id) -> str:
    return f"matches:user:{user_id}:v{_current_version(user_id)}:skill:{skill_id or 'all'}"


def get_matches(user, skill=None) -> list[dict]:
    """Ranked matches for `user`, optionally limited to one Skill. Cached ~5 minutes."""
    skill_id = skill.id if skill is not None else None
    key = _cache_key(user.id, skill_id)
    cached = cache.get(key)
    if cached is not None:
        return cached
    matches = _rank_matches(user, skill_id)
    cache.set(key, matches, CACHE_TTL_SECONDS)
    return matches
