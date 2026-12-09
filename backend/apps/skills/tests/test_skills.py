import pytest
from django.db import IntegrityError, transaction
from rest_framework.test import APIClient

from apps.skills.models import Skill, StudentSkill
from apps.skills.services import normalize_skill_name

pytestmark = pytest.mark.django_db


# ---- normalization & model constraints ----------------------------------------------------
def test_normalize():
    assert normalize_skill_name("  Python  ") == "python"
    assert normalize_skill_name("UI   UX") == "ui ux"


def test_skill_save_sets_normalized_and_collapses_spaces():
    s = Skill.objects.create(name="  Machine   Learning ")
    assert s.name == "Machine Learning" and s.normalized_name == "machine learning"


def test_duplicate_normalized_name_rejected_by_db():
    Skill.objects.create(name="Python")
    with pytest.raises(IntegrityError), transaction.atomic():
        Skill.objects.create(name="python")


def test_proficiency_check_constraint(me):
    s = Skill.objects.create(name="Go")
    with pytest.raises(IntegrityError), transaction.atomic():
        StudentSkill.objects.create(student=me, skill=s, skill_type="offered", proficiency_level=9)


# ---- categories & catalogue ---------------------------------------------------------------
def test_categories_only_active(api, categories):
    r = api.get("/api/v1/skills/categories/")
    assert r.status_code == 200
    assert {c["slug"] for c in r.json()} == {"programming", "design"}


def test_create_skill_is_case_insensitive_get_or_create(api, categories):
    r1 = api.post("/api/v1/skills/", {"name": "Python"}, format="json")
    r2 = api.post("/api/v1/skills/", {"name": " python "}, format="json")
    assert r1.status_code == 201 and r2.status_code == 200
    assert r1.json()["id"] == r2.json()["id"]
    assert Skill.objects.count() == 1


def test_create_skill_with_category(api, categories):
    r = api.post(
        "/api/v1/skills/",
        {"name": "Figma", "category_id": str(categories["design"].id)},
        format="json",
    )
    assert r.status_code == 201 and r.json()["category"]["slug"] == "design"


def test_inactive_category_rejected(api, categories):
    r = api.post(
        "/api/v1/skills/", {"name": "X", "category_id": str(categories["off"].id)}, format="json"
    )
    assert r.status_code == 400


def test_list_skills_search_and_category_filter(api, categories):
    Skill.objects.create(name="Python", category=categories["prog"])
    Skill.objects.create(name="Pytorch", category=categories["prog"])
    Skill.objects.create(name="Figma", category=categories["design"])
    r = api.get("/api/v1/skills/?q=PY")
    assert {s["name"] for s in r.json()["results"]} == {"Python", "Pytorch"}
    r = api.get("/api/v1/skills/?category=design")  # by slug
    assert [s["name"] for s in r.json()["results"]] == ["Figma"]
    r = api.get(f"/api/v1/skills/?category={categories['prog'].id}")  # by uuid
    assert len(r.json()["results"]) == 2
    assert api.get("/api/v1/skills/?category=nope").status_code == 400
    assert api.get("/api/v1/skills/?q=zzzz").json()["results"] == []


# ---- my skills CRUD -----------------------------------------------------------------------
def test_add_by_name_creates_skill_and_link(api, me):
    r = api.post(
        "/api/v1/skills/my/",
        {
            "skill_name": "Python",
            "skill_type": "offered",
            "proficiency_level": 4,
            "teaching_experience": "2 yrs tutoring",
        },
        format="json",
    )
    assert r.status_code == 201, r.content
    assert r.json()["skill"]["normalized_name"] == "python"
    assert StudentSkill.objects.filter(student=me).count() == 1


def test_add_by_id(api):
    s = Skill.objects.create(name="Guitar")
    r = api.post(
        "/api/v1/skills/my/",
        {"skill_id": str(s.id), "skill_type": "wanted", "learning_objective": "Play songs"},
        format="json",
    )
    assert r.status_code == 201 and r.json()["proficiency_level"] == 3


def test_duplicate_same_type_rejected_even_with_different_case(api):
    body = {"skill_name": "Python", "skill_type": "offered"}
    assert api.post("/api/v1/skills/my/", body, format="json").status_code == 201
    r = api.post("/api/v1/skills/my/", {**body, "skill_name": "PYTHON"}, format="json")
    assert r.status_code == 400
    # same skill as the other type is fine
    assert (
        api.post(
            "/api/v1/skills/my/", {"skill_name": "python", "skill_type": "wanted"}, format="json"
        ).status_code
        == 201
    )


@pytest.mark.parametrize(
    "body",
    [
        {"skill_type": "offered"},  # neither id nor name
        {"skill_name": "A", "skill_type": "offered", "proficiency_level": 0},
        {"skill_name": "A", "skill_type": "offered", "proficiency_level": 6},
        {"skill_name": "A", "skill_type": "bogus"},
        {"skill_name": "A", "skill_type": "offered", "learning_objective": "x"},
        {"skill_name": "A", "skill_type": "wanted", "teaching_experience": "x"},
        {"skill_name": "   ", "skill_type": "offered"},
    ],
)
def test_invalid_payloads(api, body):
    assert api.post("/api/v1/skills/my/", body, format="json").status_code == 400


def test_list_mine_only_and_type_filter(api, me, make_student, give_skill):
    other = make_student("Other")
    give_skill(me, "Python", "offered")
    give_skill(me, "Guitar", "wanted")
    give_skill(other, "Java", "offered")
    assert len(api.get("/api/v1/skills/my/").json()) == 2
    r = api.get("/api/v1/skills/my/?type=wanted").json()
    assert [x["skill"]["name"] for x in r] == ["Guitar"]


def test_patch_and_delete_own(api, me, give_skill):
    ss = give_skill(me, "Python", "offered")
    r = api.patch(f"/api/v1/skills/my/{ss.id}/", {"proficiency_level": 5}, format="json")
    assert r.status_code == 200 and r.json()["proficiency_level"] == 5
    # skill and type are immutable
    r = api.patch(f"/api/v1/skills/my/{ss.id}/", {"skill_type": "wanted"}, format="json")
    ss.refresh_from_db()
    assert ss.skill_type == "offered"
    assert api.delete(f"/api/v1/skills/my/{ss.id}/").status_code == 204
    assert not StudentSkill.objects.filter(id=ss.id).exists()


def test_cannot_touch_another_students_skill(api, make_student, give_skill):
    other = make_student("Other")
    ss = give_skill(other, "Python", "offered")
    url = f"/api/v1/skills/my/{ss.id}/"
    assert api.get(url).status_code == 403
    assert api.patch(url, {"proficiency_level": 1}, format="json").status_code == 403
    assert api.delete(url).status_code == 403
    ss.refresh_from_db()
    assert ss.proficiency_level == 3


def test_unauthenticated_is_401(anon):
    for url in ("/api/v1/skills/", "/api/v1/skills/my/", "/api/v1/skills/categories/"):
        assert anon.get(url).status_code == 401


def test_admin_role_is_not_a_student(make_student):
    admin = make_student("Admin")
    admin.role = "admin"
    admin.save()
    c = APIClient()
    c.force_authenticate(admin)
    assert c.get("/api/v1/skills/my/").status_code == 403
