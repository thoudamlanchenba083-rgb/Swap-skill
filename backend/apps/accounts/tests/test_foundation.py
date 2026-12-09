"""Phase 2 foundation tests: health check, OpenAPI schema, JWT stub, permissions, and seed command."""
import pytest
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import AllowedCollegeDomain, User
from apps.accounts.permissions import (
    IsAdmin,
    IsOwner,
    IsParticipant,
    IsStudent,
    get_current_student,
)
from apps.profiles.models import StudentProfile
from apps.scheduling.models import AvailabilitySlot
from apps.skills.models import Skill, SkillCategory, StudentSkill


@pytest.mark.django_db
def test_health_endpoint_returns_ok():
    client = APIClient()
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


@pytest.mark.django_db
def test_openapi_schema_endpoint_returns_valid_schema():
    client = APIClient()
    response = client.get("/api/schema/")
    assert response.status_code == 200
    assert "openapi" in response.content.decode("utf-8")


@pytest.mark.django_db
def test_seed_data_command_is_idempotent():
    call_command("seed_data")
    call_command("seed_data")

    assert AllowedCollegeDomain.objects.count() == 4
    assert SkillCategory.objects.count() == 6
    assert Skill.objects.count() == 10
    assert User.objects.filter(role=User.Role.STUDENT).count() == 6
    assert StudentProfile.objects.count() == 6
    assert StudentSkill.objects.count() >= 12
    assert AvailabilitySlot.objects.count() == 12


@pytest.mark.django_db
def test_jwt_login_and_day0_permissions():
    call_command("seed_data")
    client = APIClient()
    login_url = reverse("accounts:token-obtain-pair")

    resp = client.post(
        login_url,
        {"email": "alex.rivera@mit.edu", "password": "SeedPass123!"},
        format="json",
    )
    assert resp.status_code == 200
    assert "access" in resp.data
    assert "refresh" in resp.data

    alex = User.objects.get(email="alex.rivera@mit.edu")
    maya = User.objects.get(email="maya.lin@mit.edu")
    admin = User.objects.create_superuser(email="admin@skillswap.edu", password="AdminPass123!")

    class DummyRequest:
        def __init__(self, user):
            self.user = user

    assert IsStudent().has_permission(DummyRequest(alex), None) is True
    assert IsStudent().has_permission(DummyRequest(admin), None) is False
    assert IsAdmin().has_permission(DummyRequest(admin), None) is True
    assert IsAdmin().has_permission(DummyRequest(alex), None) is False

    alex_profile = get_current_student(DummyRequest(alex))
    assert alex_profile.full_name == "Alex Rivera"
    assert IsOwner().has_object_permission(DummyRequest(alex), None, alex_profile) is True
    assert IsOwner().has_object_permission(DummyRequest(maya), None, alex_profile) is False
    assert isinstance(IsParticipant(), IsParticipant)
