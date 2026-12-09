import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from apps.accounts.models import AllowedCollegeDomain, User
from apps.profiles.models import StudentProfile

PASSWORD = "Str0ng-Passw0rd!"


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()


@pytest.fixture(autouse=True)
def _run_on_commit_immediately(monkeypatch):
    """pytest-django wraps tests in a transaction that never commits, so on_commit hooks
    (used for sending e-mail) would never run. Run them inline instead."""
    monkeypatch.setattr(
        "django.db.transaction.on_commit", lambda func, using=None, robust=False: func()
    )


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def domain(db):
    return AllowedCollegeDomain.objects.create(domain="mit.edu", college_name="MIT")


@pytest.fixture
def make_student(db):
    counter = {"n": 0}

    def _make(email=None, verified=True, active=True, full_name="Test Student", **profile):
        counter["n"] += 1
        email = email or f"student{counter['n']}@mit.edu"
        user = User.objects.create_user(
            email=email, password=PASSWORD, is_verified=verified, is_active=active
        )
        StudentProfile.objects.create(user=user, full_name=full_name, college_name="MIT", **profile)
        return user

    return _make


@pytest.fixture
def student(make_student):
    return make_student(email="alice@mit.edu", full_name="Alice")


@pytest.fixture
def other_student(make_student):
    return make_student(email="bob@mit.edu", full_name="Bob", bio="Loves Python")


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(email="admin@mit.edu", password=PASSWORD)


@pytest.fixture
def login(api):
    """Return a function that logs a user in and returns a ready-to-use client + tokens."""

    def _login(user):
        resp = api.post("/api/v1/auth/login/", {"email": user.email, "password": PASSWORD})
        assert resp.status_code == 200, resp.content
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
        client.tokens = resp.data
        return client

    return _login
