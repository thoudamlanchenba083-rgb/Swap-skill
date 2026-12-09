"""Pure factor functions: no database."""

import pytest

from apps.matching import services as m


def test_skill_compatibility_full_reciprocal_is_100():
    s, fwd, rev = m.skill_compatibility({"py"}, {"ux"}, {"ux"}, {"py"})
    assert (s, fwd, rev) == (100.0, 100.0, 100.0)


def test_skill_compatibility_one_way_is_at_most_50():
    s, fwd, rev = m.skill_compatibility({"py"}, set(), set(), {"py"})
    assert (s, fwd, rev) == (50.0, 100.0, 0.0)


def test_skill_compatibility_partial_and_empty():
    s, fwd, _ = m.skill_compatibility({"a", "b"}, set(), set(), {"a"})
    assert fwd == 50.0 and s == 25.0
    assert m.skill_compatibility(set(), set(), set(), {"a"})[0] == 0.0


@pytest.mark.parametrize(
    "teacher,target,expected",
    [(5, 3, 100), (3, 3, 100), (2, 3, 75), (1, 3, 50), (1, 5, 0), (1, 4, 25)],
)
def test_proficiency_pair_score(teacher, target, expected):
    assert m.proficiency_pair_score(teacher, target) == expected


def test_proficiency_suitability_mean_and_empty():
    # A wants py@3, B teaches py@5 -> 100; B wants ux@4, A teaches ux@2 -> 50
    p = m.proficiency_suitability({"py": 3}, {"ux": 2}, {"ux": 4}, {"py": 5})
    assert p == 75.0
    assert m.proficiency_suitability({}, {}, {}, {}) == 0.0


def test_college_score():
    assert m.college_score("MIT", "same_college", " mit ") == 100.0
    assert m.college_score("MIT", "any", "Stanford") == 50.0
    assert m.college_score("MIT", "same_college", "Stanford") == 0.0
    assert m.college_score("", "any", "") == 50.0  # blank is never "same"
    assert m.college_score("", "same_college", "") == 0.0


def test_rating_score():
    assert m.rating_score(0, 0) == 50.0
    assert m.rating_score(4.5, 4) == 90.0
    assert m.rating_score(5, 1) == 100.0
    assert m.rating_score(0.5, 2) == 10.0


def test_worked_example_scores_93_5():
    """docs/MATCHING_SPEC.md section 5: Python / UI-UX benchmark."""
    s, _, _ = m.skill_compatibility({"py"}, {"ux"}, {"ux"}, {"py"})
    a = 140 / 200 * 100
    p = m.proficiency_suitability({"py": 3}, {"ux": 4}, {"ux": 3}, {"py": 5})
    c = m.college_score("MIT", "same_college", "MIT")
    r = m.rating_score(4.5, 4)
    assert (s, a, p, c, r) == (100.0, 70.0, 100.0, 100.0, 90.0)
    assert m.combine_factors(s, a, p, c, r) == 93.5


def test_classify():
    assert m.classify({"x"}, {"y"}, {"y"}, {"x"}) == m.RECIPROCAL
    assert m.classify({"x"}, set(), set(), {"x"}) == m.ONE_WAY
    assert (
        m.classify({"x"}, {"y"}, {"y"}, set()) == m.NO_MATCH
    )  # only A can teach: not a match for A


def test_sort_key_orders_reciprocal_first_then_score_then_rating():
    def mk(t, score, rating, count, sid):
        return {
            "match_type": t,
            "score": score,
            "student_id": sid,
            "profile": {"avg_rating": rating, "review_count": count},
        }

    items = [
        mk("one_way", 90, 5, 9, "a"),
        mk("reciprocal", 60, 1, 1, "b"),
        mk("reciprocal", 60, 4, 1, "c"),
        mk("reciprocal", 80, 1, 1, "d"),
        mk("reciprocal", 60, 4, 3, "e"),
        mk("reciprocal", 60, 4, 3, "0"),
    ]
    assert [i["student_id"] for i in sorted(items, key=m.sort_key)] == [
        "d",
        "0",
        "e",
        "c",
        "b",
        "a",
    ]
