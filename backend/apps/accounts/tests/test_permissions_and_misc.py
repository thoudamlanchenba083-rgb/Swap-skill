import pytest
from django.db import IntegrityError, transaction
from rest_framework.exceptions import NotAuthenticated, PermissionDenied
from rest_framework.test import APIRequestFactory

from apps.accounts.models import AllowedCollegeDomain, User
from apps.accounts.permissions import IsAdmin, IsOwner, IsStudent, get_current_student


def _req(user=None):
    request = APIRequestFactory().get("/")
    from django.contrib.auth.models import AnonymousUser

    request.user = user or AnonymousUser()
    return request


@pytest.mark.django_db
class TestPermissionClasses:
    def test_is_student(self, student, make_student, admin_user):
        assert IsStudent().has_permission(_req(student), None)
        assert not IsStudent().has_permission(_req(make_student(verified=False)), None)
        assert not IsStudent().has_permission(_req(make_student(active=False)), None)
        assert not IsStudent().has_permission(_req(admin_user), None)
        assert not IsStudent().has_permission(_req(), None)

    def test_is_admin(self, student, admin_user):
        assert IsAdmin().has_permission(_req(admin_user), None)
        assert not IsAdmin().has_permission(_req(student), None)
        assert not IsAdmin().has_permission(_req(), None)

    def test_is_owner_object_checks(self, student, other_student):
        class Obj:
            def __init__(self, **kw):
                self.__dict__.update(kw)

        owner = IsOwner()
        req = _req(student)
        assert owner.has_object_permission(req, None, Obj(user_id=student.id))
        assert owner.has_object_permission(req, None, Obj(student_id=student.id))
        assert owner.has_object_permission(req, None, Obj(id=student.id))
        assert not owner.has_object_permission(req, None, Obj(user_id=other_student.id))
        assert not owner.has_object_permission(req, None, Obj(student_id=other_student.id))

    def test_get_current_student(self, student, make_student, admin_user):
        assert get_current_student(_req(student)) == student.profile
        with pytest.raises(NotAuthenticated):
            get_current_student(_req())
        with pytest.raises(PermissionDenied):
            get_current_student(_req(make_student(verified=False)))
        with pytest.raises(PermissionDenied):
            get_current_student(_req(admin_user))


@pytest.mark.django_db
class TestModels:
    def test_email_unique_case_insensitive_at_db_level(self, db):
        User.objects.create_user(email="a@mit.edu", password="x")
        with pytest.raises(IntegrityError), transaction.atomic():
            User.objects.bulk_create([User(email="A@MIT.EDU")])

    def test_user_save_normalises_email(self, db):
        assert User.objects.create_user(email="  Foo@MIT.edu ", password="x").email == "foo@mit.edu"

    def test_domain_normalised(self, db):
        assert (
            AllowedCollegeDomain.objects.create(domain=" @MIT.edu ", college_name="x").domain
            == "mit.edu"
        )

    def test_superuser_defaults(self, admin_user):
        assert admin_user.role == "admin" and admin_user.is_verified and admin_user.is_staff


@pytest.mark.django_db
class TestHealthAndContract:
    def test_health(self, api):
        resp = api.get("/api/v1/health/")
        assert resp.status_code == 200 and resp.data["database"] == "ok"

    def test_openapi_schema_lists_phase3_endpoints(self, api):
        resp = api.get("/api/v1/schema/")
        assert resp.status_code == 200
        paths = resp.content.decode()
        for p in (
            "/api/v1/auth/register/",
            "/api/v1/auth/login/",
            "/api/v1/profiles/me/",
            "/api/v1/profiles/{id}/",
            "/api/v1/profiles/me/avatar/",
        ):
            assert p in paths

    def test_unknown_route_404(self, api):
        resp = api.get("/api/v1/nope/")
        assert resp.status_code == 404

    def test_add_college_domain_command(self, db):
        from django.core.management import call_command

        call_command("add_college_domain", "@Iitm.ac.in", "IIT Madras")
        call_command("add_college_domain", "iitm.ac.in", "IIT Madras (updated)")
        d = AllowedCollegeDomain.objects.get(domain="iitm.ac.in")
        assert d.college_name == "IIT Madras (updated)"
