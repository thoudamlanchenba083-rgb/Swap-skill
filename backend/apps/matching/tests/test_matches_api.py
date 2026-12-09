import pytest
from django.core.cache import cache

from apps.matching import services
from apps.moderation.models import UserBlock
from apps.scheduling.models import AvailabilitySlot  # noqa: F401
from apps.skills.models import StudentSkill


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()


def ids(resp):
    return [r["student_id"] for r in resp.data["results"]]


def get(api, **params):
    return api.get("/api/v1/matches/", params)


@pytest.fixture
def world(me, make_student, give_skill):
    """me teaches UX, wants Python. recip: Python<->UX. oneway: Python only."""
    give_skill(me, "Python", "wanted", level=3)
    give_skill(me, "UI-UX", "offered", level=4)
    recip = make_student("Recip")
    give_skill(recip, "Python", "offered", level=5)
    give_skill(recip, "UI-UX", "wanted", level=3)
    oneway = make_student("OneWay")
    give_skill(oneway, "Python", "offered", level=5)
    return me, recip, oneway


def test_requires_login(anon):
    assert anon.get("/api/v1/matches/").status_code == 401


def test_unverified_student_forbidden(make_student, anon):
    from rest_framework.test import APIClient

    c = APIClient()
    c.force_authenticate(make_student(verified=False))
    assert c.get("/api/v1/matches/").status_code == 403


def test_reciprocal_ranks_above_one_way(api, world):
    _, recip, oneway = world
    resp = get(api)
    assert resp.status_code == 200
    assert ids(resp) == [str(recip.id), str(oneway.id)]
    first, second = resp.data["results"]
    assert (first["match_type"], second["match_type"]) == ("reciprocal", "one_way")
    assert first["score"] > second["score"]


def test_response_shape_and_breakdown(api, world):
    row = get(api).data["results"][0]
    assert set(row) == {
        "student_id",
        "score",
        "match_type",
        "profile",
        "breakdown",
        "matched_skills",
    }
    assert set(row["breakdown"]) == {
        "skill_compatibility",
        "availability",
        "proficiency",
        "college",
        "rating",
    }
    assert "email" not in row["profile"]
    assert row["matched_skills"] == {"they_teach_you": ["Python"], "you_teach_them": ["UI-UX"]}
    total = sum(f["contribution"] for f in row["breakdown"].values())
    assert total == pytest.approx(row["score"], abs=0.05)


def test_reciprocal_beats_one_way_even_with_lower_score(me, api, make_student, give_skill):
    give_skill(me, "Python", "wanted", level=1)
    give_skill(me, "Go", "wanted", level=1)
    give_skill(me, "UI-UX", "offered", level=1)
    weak_recip = make_student("WeakRecip", college="Elsewhere")
    give_skill(weak_recip, "Python", "offered", level=1)
    give_skill(weak_recip, "UI-UX", "wanted", level=5)
    strong_oneway = make_student("StrongOneWay", avg_rating=5, review_count=10)
    give_skill(strong_oneway, "Python", "offered", level=5)
    give_skill(strong_oneway, "Go", "offered", level=5)
    rows = get(api).data["results"]
    assert [r["match_type"] for r in rows] == ["reciprocal", "one_way"]
    assert rows[0]["score"] < rows[1]["score"]


def test_worked_example_end_to_end(api, me, make_student, give_skill, monkeypatch):
    me.profile.college_preference = "same_college"
    me.profile.save()
    give_skill(me, "Python", "wanted", level=3)
    give_skill(me, "UI-UX", "offered", level=4)
    b = make_student("B", college="NIT Manipur", avg_rating="4.50", review_count=4)
    give_skill(b, "Python", "offered", level=5)
    give_skill(b, "UI-UX", "wanted", level=3)
    monkeypatch.setattr(
        "apps.scheduling.services.get_availability_overlap", lambda x, y: 140 / 200 * 100
    )
    row = get(api).data["results"][0]
    assert row["score"] == 93.5
    assert row["match_type"] == "reciprocal"
    assert services.get_match_score(me, b)["score"] == 93.5


# ---- edge cases ---------------------------------------------------------------------------


def test_no_wanted_skills_returns_empty(api, me, make_student, give_skill):
    give_skill(me, "UI-UX", "offered")
    other = make_student()
    give_skill(other, "Python", "offered")
    resp = get(api)
    assert resp.status_code == 200 and resp.data["count"] == 0


def test_no_candidates_returns_empty(api, me, give_skill):
    give_skill(me, "Python", "wanted")
    assert get(api).data["count"] == 0


def test_self_is_excluded(api, me, give_skill):
    give_skill(me, "Python", "wanted")
    give_skill(me, "Python", "offered")
    assert get(api).data["count"] == 0


def test_inactive_and_unverified_excluded(api, world, make_student, give_skill):
    _, recip, oneway = world
    recip.is_active = False
    recip.save()
    oneway.is_verified = False
    oneway.save()
    assert get(api).data["count"] == 0


@pytest.mark.parametrize("direction", ["i_blocked_them", "they_blocked_me"])
def test_blocked_users_excluded(api, world, direction):
    me, recip, oneway = world
    a, b = (me, recip) if direction == "i_blocked_them" else (recip, me)
    UserBlock.objects.create(blocker=a, blocked=b)
    assert ids(get(api)) == [str(oneway.id)]


def test_no_availability_data_uses_stub_100(api, world):
    row = get(api).data["results"][0]
    assert row["breakdown"]["availability"]["value"] == 100.0


def test_college_preference_affects_score(api, me, give_skill, make_student):
    give_skill(me, "Python", "wanted")
    other = make_student(college="Other U")
    give_skill(other, "Python", "offered")
    any_score = get(api).data["results"][0]["breakdown"]["college"]["value"]
    me.profile.college_preference = "same_college"
    me.profile.save()
    strict = get(api).data["results"][0]["breakdown"]["college"]["value"]
    assert (any_score, strict) == (50.0, 0.0)


def test_skill_filter_by_name_and_id(api, me, give_skill, make_student):
    give_skill(me, "Python", "wanted")
    give_skill(me, "Go", "wanted")
    py, go = make_student("Py"), make_student("Go")
    give_skill(py, "Python", "offered")
    give_skill(go, "Go", "offered")
    assert ids(get(api, skill="python")) == [str(py.id)]
    gid = StudentSkill.objects.get(student=go).skill_id
    assert ids(get(api, skill=str(gid))) == [str(go.id)]
    assert get(api, skill="Rust").data["count"] == 0
    assert get(api).data["count"] == 2


def test_skill_filter_not_wanted_by_me_returns_nothing(api, me, give_skill, make_student):
    give_skill(me, "Python", "wanted")
    other = make_student()
    give_skill(other, "Go", "offered")
    assert get(api, skill="Go").data["count"] == 0


def test_pagination(api, me, give_skill, make_student):
    give_skill(me, "Python", "wanted")
    for i in range(5):
        give_skill(make_student(f"S{i}"), "Python", "offered")
    resp = get(api, page_size=2)
    assert resp.data["count"] == 5 and len(resp.data["results"]) == 2


# ---- query count & caching ----------------------------------------------------------------


def test_query_count_is_constant(api, me, give_skill, make_student, django_assert_max_num_queries):
    give_skill(me, "Python", "wanted")
    for i in range(3):
        give_skill(make_student(f"A{i}"), "Python", "offered")
    with django_assert_max_num_queries(12):
        services._rank_matches(me)
    for i in range(30):
        give_skill(make_student(f"B{i}"), "Python", "offered")
    with django_assert_max_num_queries(12):
        assert len(services._rank_matches(me)) == 33


def test_second_request_served_from_cache(api, world, django_assert_num_queries):
    me, *_ = world
    services.get_matches(me)
    with django_assert_num_queries(0):
        services.get_matches(me)


def test_cache_invalidated_on_skill_change(api, world, give_skill):
    me, recip, oneway = world
    assert get(api).data["count"] == 2
    StudentSkill.objects.filter(student=oneway, skill_type="offered").delete()  # their change
    assert get(api).data["count"] == 2  # not my data: absorbed by TTL (spec section 6)
    give_skill(me, "Go", "wanted")  # my change -> fresh
    assert get(api).data["count"] == 1


def test_cache_invalidated_on_block_profile_and_availability(api, world):
    me, recip, oneway = world
    assert get(api).data["count"] == 2
    UserBlock.objects.create(blocker=me, blocked=oneway)
    assert ids(get(api)) == [str(recip.id)]
    UserBlock.objects.filter(blocker=me).delete()  # unblock
    assert get(api).data["count"] == 2
    me.profile.college_preference = "same_college"
    me.profile.save()
    key = services._cache_key(me.id, None)
    assert cache.get(key) is None  # version bumped by the profile save
    get(api)
    from datetime import time

    old = services._cache_key(me.id, None)
    AvailabilitySlot.objects.create(
        student=me, day_of_week=0, start_time_utc=time(9), end_time_utc=time(10)
    )
    assert services._cache_key(me.id, None) != old


def test_per_user_cache_isolation(world, make_student, give_skill):
    me, recip, _ = world
    services.get_matches(me)
    assert services.get_matches(recip) is not services.get_matches(me)
