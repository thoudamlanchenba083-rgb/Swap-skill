import time

import pytest
from django.core.management import call_command
from django.db import connection
from django.test.utils import CaptureQueriesContext

from apps.accounts.models import User
from apps.discovery import services

pytestmark = pytest.mark.django_db
URL = "/api/v1/discover/"


@pytest.fixture
def world(make_student, give_skill, categories):
    """Me (wants Python) + a spread of peers."""
    prog, design = categories["prog"], categories["design"]
    a = make_student("Asha Rao", college="NIT Manipur", avg_rating=4.8, review_count=10)
    b = make_student("Bala Iyer", college="IIT Madras", avg_rating=3.5, review_count=4)
    c = make_student("Chitra Nair", college="NIT Manipur", avg_rating=4.9, review_count=2)
    give_skill(a, "Python", "offered", 5, prog)
    give_skill(a, "Figma", "offered", 2, design)
    give_skill(b, "Python", "offered", 2, prog)
    give_skill(b, "Pytorch", "offered", 4, prog)
    give_skill(c, "Figma", "offered", 4, design)
    give_skill(c, "Python", "wanted", 3, prog)
    return {"a": a, "b": b, "c": c}


def names(resp):
    assert resp.status_code == 200, resp.content
    return [r["full_name"] for r in resp.json()["results"]]


def test_search_python_returns_teachers_only(api, world):
    # Chitra only WANTS Python, so she must not appear.
    assert set(names(api.get(URL, {"q": "Python"}))) == {"Asha Rao", "Bala Iyer"}


def test_search_is_case_insensitive(api, world):
    assert set(names(api.get(URL, {"q": "pYtHoN"}))) == {"Asha Rao", "Bala Iyer"}


def test_typo_tolerance_via_trigram(api, world):
    assert "Asha Rao" in names(api.get(URL, {"q": "pyton"}))


def test_search_by_student_name(api, world):
    assert names(api.get(URL, {"q": "chitra"})) == ["Chitra Nair"]


def test_name_match_requires_a_qualifying_skill(api, world):
    # Chitra only has an offered Figma skill; a category filter for programming excludes her.
    r = api.get(URL, {"q": "chitra", "category": "programming"})
    assert names(r) == []


def test_skill_type_wanted(api, world):
    assert names(api.get(URL, {"q": "python", "skill_type": "wanted"})) == ["Chitra Nair"]


def test_filter_category_by_slug_and_uuid(api, world, categories):
    assert set(names(api.get(URL, {"category": "design"}))) == {"Asha Rao", "Chitra Nair"}
    r = api.get(URL, {"category": str(categories["design"].id)})
    assert set(names(r)) == {"Asha Rao", "Chitra Nair"}


def test_filter_proficiency_min_applies_to_same_skill_row(api, world):
    # Asha: Python 5, Figma 2. Bala: Python 2, Pytorch 4. Chitra: Figma 4.
    r = api.get(URL, {"q": "figma", "proficiency_min": 4})
    assert names(r) == ["Chitra Nair"]  # Asha's Figma is only level 2
    r = api.get(URL, {"q": "python", "proficiency_min": 4})
    assert names(r) == ["Asha Rao"]


def test_filter_college(api, world):
    assert set(names(api.get(URL, {"college": "nit manipur"}))) == {"Asha Rao", "Chitra Nair"}


def test_combined_filters(api, world):
    r = api.get(
        URL, {"q": "py", "college": "IIT Madras", "category": "programming", "proficiency_min": 4}
    )
    assert names(r) == ["Bala Iyer"]  # via Pytorch (level 4)


def test_empty_results(api, world):
    r = api.get(URL, {"q": "zzzzzzqqq"})
    assert r.status_code == 200
    assert r.json()["results"] == [] and r.json()["count"] == 0


def test_relevance_exact_over_prefix_over_substring(api, make_student, give_skill):
    x = make_student("X", avg_rating=1)
    y = make_student("Y", avg_rating=2)
    z = make_student("Z", avg_rating=5)
    give_skill(x, "Java", "offered")  # exact
    give_skill(y, "Javascript", "offered")  # prefix
    give_skill(z, "Nodejava", "offered")  # substring, but best rating
    assert names(api.get(URL, {"q": "java"})) == ["X", "Y", "Z"]


def test_sort_by_rating(api, world):
    assert names(api.get(URL, {"sort": "rating"})) == ["Chitra Nair", "Asha Rao", "Bala Iyer"]
    # rating sort overrides relevance even when searching
    r = api.get(URL, {"q": "python", "sort": "rating"})
    assert names(r) == ["Asha Rao", "Bala Iyer"]


def test_default_no_query_lists_everyone_with_the_skill_type(api, world):
    assert len(names(api.get(URL))) == 3


def test_excludes_self_unverified_inactive_admin(api, me, world, make_student, give_skill):
    give_skill(me, "Python", "offered")
    u1 = make_student("Unverified", verified=False)
    u2 = make_student("Inactive")
    u2.is_active = False
    u2.save()
    u3 = make_student("AdminGuy")
    u3.role = "admin"
    u3.save()
    for u in (u1, u2, u3):
        give_skill(u, "Python", "offered")
    got = set(names(api.get(URL, {"q": "python"})))
    assert got == {"Asha Rao", "Bala Iyer"}


def test_excludes_blocked_users_via_moderation_hook(api, world, monkeypatch):
    monkeypatch.setattr(services, "get_blocked_user_ids", lambda user: {world["a"].id})
    assert "Asha Rao" not in names(api.get(URL, {"q": "python"}))


def test_response_exposes_public_fields_only(api, world):
    item = api.get(URL, {"q": "pytorch"}).json()["results"][0]
    assert "email" not in item and "timezone" not in item and "college_preference" not in item
    assert item["skills"][0]["name"] in {"Pytorch", "Python"}
    assert item["id"] == str(world["b"].id)


def test_pagination(api, make_student, give_skill):
    for i in range(25):
        give_skill(make_student(f"P{i:02d}"), "Python", "offered")
    r1 = api.get(URL, {"page_size": 10}).json()
    assert r1["count"] == 25 and len(r1["results"]) == 10 and r1["next"]
    r3 = api.get(URL, {"page_size": 10, "page": 3}).json()
    assert len(r3["results"]) == 5 and r3["next"] is None
    # page_size capped at 50; pages never overlap
    assert len(api.get(URL, {"page_size": 500}).json()["results"]) == 25
    ids = []
    for page in (1, 2, 3):
        ids += [x["id"] for x in api.get(URL, {"page_size": 10, "page": page}).json()["results"]]
    assert len(set(ids)) == 25
    assert api.get(URL, {"page": 99}).status_code == 404


@pytest.mark.parametrize(
    "params",
    [
        {"proficiency_min": 9},
        {"proficiency_min": "x"},
        {"skill_type": "nope"},
        {"sort": "bad"},
        {"category": "does-not-exist", "q": "a"},
    ],
)
def test_invalid_params_400(api, world, params):
    assert api.get(URL, params).status_code == 400


def test_auth_required(anon):
    assert anon.get(URL).status_code == 401


def test_query_count_is_constant(api, make_student, give_skill):
    def run():
        with CaptureQueriesContext(connection) as ctx:
            assert api.get(URL, {"q": "python", "page_size": 50}).status_code == 200
        return len(ctx)

    for i in range(3):
        give_skill(make_student(f"A{i}"), "Python", "offered")
    small = run()
    for i in range(30):
        s = make_student(f"B{i}")
        give_skill(s, "Python", "offered")
        give_skill(s, "Figma", "offered")
    assert run() == small  # no N+1
    assert small <= 6


def test_performance_1000_students(api, me):
    call_command("seed_discovery_demo", students=1000, verbosity=0)
    assert User.objects.count() == 1001
    api.get(URL, {"q": "python"})  # warm-up (plan cache, connection)
    timings = []
    for q in ("python", "pyton", "design", ""):
        t = time.perf_counter()
        r = api.get(URL, {"q": q, "page_size": 20})
        timings.append((q, round((time.perf_counter() - t) * 1000)))
        assert r.status_code == 200
    print("discover timings (ms):", timings)
    assert all(ms < 600 for _, ms in timings), timings
