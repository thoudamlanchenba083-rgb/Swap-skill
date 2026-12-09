import itertools

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.profiles.models import StudentProfile
from apps.skills.models import SkillCategory, StudentSkill

_counter = itertools.count(1)


@pytest.fixture
def make_student(db):
    def _make(full_name="Test Student", college="NIT Manipur", verified=True, **profile):
        n = next(_counter)
        user = User.objects.create_user(
            email=f"s{n}@college.edu", password="pass12345", is_verified=verified
        )
        StudentProfile.objects.update_or_create(
            user=user, defaults=dict(full_name=full_name, college_name=college, **profile)
        )
        return user

    return _make


@pytest.fixture
def give_skill(db):
    def _give(user, skill_name, skill_type="offered", level=3, category=None, **extra):
        from apps.skills.services import get_or_create_skill

        skill, _ = get_or_create_skill(skill_name, category)
        return StudentSkill.objects.create(
            student=user, skill=skill, skill_type=skill_type, proficiency_level=level, **extra
        )

    return _give


@pytest.fixture
def categories(db):
    return {
        "prog": SkillCategory.objects.create(name="Programming", slug="programming"),
        "design": SkillCategory.objects.create(name="Design", slug="design"),
        "off": SkillCategory.objects.create(name="Hidden", slug="hidden", is_active=False),
    }


@pytest.fixture
def me(make_student):
    return make_student("Me Myself")


@pytest.fixture
def api(me):
    client = APIClient()
    client.force_authenticate(me)
    return client


@pytest.fixture
def anon():
    return APIClient()
