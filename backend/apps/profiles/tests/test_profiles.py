import uuid

import pytest

from apps.accounts.models import User

ME = "/api/v1/profiles/me/"


def public(pid):
    return f"/api/v1/profiles/{pid}/"


@pytest.mark.django_db
class TestAccessControl:
    """Exit criterion: unauthenticated / unauthorised requests get 401 or 403."""

    @pytest.mark.parametrize("method", ["get", "patch", "delete"])
    def test_me_requires_authentication(self, api, method):
        assert getattr(api, method)(ME).status_code == 401

    def test_avatar_requires_authentication(self, api):
        assert api.post(ME + "avatar/").status_code == 401

    def test_public_profile_requires_authentication(self, api, student):
        assert api.get(public(student.profile.id)).status_code == 401

    @pytest.mark.parametrize("method", ["get", "patch", "delete"])
    def test_unverified_student_gets_403(self, make_student, login, method):
        client = login(make_student(verified=False))
        assert getattr(client, method)(ME).status_code == 403

    def test_unverified_student_cannot_view_public_profile(self, make_student, login, student):
        client = login(make_student(verified=False))
        assert client.get(public(student.profile.id)).status_code == 403

    def test_admin_has_no_student_profile_endpoint(self, admin_user, login):
        assert login(admin_user).get(ME).status_code == 403

    def test_me_cannot_be_pointed_at_another_student(self, student, other_student, login):
        """No id in the URL and ids in the body are ignored: you can only ever touch yourself."""
        client = login(student)
        resp = client.patch(ME, {"id": str(other_student.profile.id), "full_name": "Hacked"})
        assert resp.status_code == 200
        other_student.profile.refresh_from_db()
        assert other_student.profile.full_name == "Bob"
        assert resp.data["id"] == str(student.profile.id)

    def test_public_endpoint_is_read_only(self, student, other_student, login):
        client = login(student)
        url = public(other_student.profile.id)
        for method in ("patch", "put", "delete", "post"):
            assert getattr(client, method)(url, {"full_name": "x"}).status_code == 405
        other_student.profile.refresh_from_db()
        assert other_student.profile.full_name == "Bob"


@pytest.mark.django_db
class TestOwnProfile:
    def test_get_returns_private_fields(self, student, login):
        data = login(student).get(ME).data
        assert data["email"] == "alice@mit.edu"
        assert data["college_preference"] == "any"
        assert data["onboarding_completed"] is False
        assert data["timezone"] == "UTC"

    def test_patch_updates_fields(self, student, login):
        resp = login(student).patch(
            ME,
            {
                "full_name": "  Alice B  ",
                "department": "CS",
                "graduation_year": 2027,
                "bio": "Hello",
                "college_preference": "same_college",
                "timezone": "Asia/Kolkata",
                "onboarding_completed": True,
            },
        )
        assert resp.status_code == 200
        p = student.profile
        p.refresh_from_db()
        assert (p.full_name, p.department, p.graduation_year) == ("Alice B", "CS", 2027)
        assert p.college_preference == "same_college" and p.timezone == "Asia/Kolkata"
        assert p.onboarding_completed is True

    def test_read_only_fields_cannot_be_changed(self, student, login):
        resp = login(student).patch(
            ME,
            {
                "avg_rating": "5.00",
                "review_count": 99,
                "email": "evil@x.com",
                "role": "admin",
                "is_verified": False,
                "avatar_url": "http://evil/x.png",
                "college_name": "Harvard",
            },
        )
        assert resp.status_code == 200
        student.refresh_from_db()
        p = student.profile
        p.refresh_from_db()
        assert float(p.avg_rating) == 0 and p.review_count == 0 and p.avatar_url == ""
        assert student.email == "alice@mit.edu" and student.role == "student"
        assert student.is_verified is True
        assert p.college_name == "Harvard"  # editable by design (FR-02.2)

    @pytest.mark.parametrize(
        "payload",
        [
            {"full_name": "   "},
            {"graduation_year": 1850},
            {"graduation_year": 2999},
            {"college_preference": "nope"},
            {"timezone": "Mars/Olympus"},
            {"bio": "x" * 1001},
        ],
    )
    def test_validation(self, student, login, payload):
        resp = login(student).patch(ME, payload)
        assert resp.status_code == 400
        assert resp.data["error"]["code"] == "VALIDATION_ERROR"

    def test_html_in_bio_is_stored_verbatim_not_executed(self, student, login):
        """API returns JSON; escaping is the frontend's job (React escapes by default)."""
        resp = login(student).patch(ME, {"bio": "<script>alert(1)</script>"})
        assert resp.status_code == 200
        assert resp["Content-Type"].startswith("application/json")

    def test_delete_deactivates_and_revokes_tokens(self, api, student, login):
        client = login(student)
        resp = client.delete(ME)
        assert resp.status_code == 200
        assert User.objects.get(pk=student.pk).is_active is False
        assert client.get(ME).status_code == 401  # access token no longer authenticates
        assert (
            api.post(
                "/api/v1/auth/token/refresh/", {"refresh": client.tokens["refresh"]}
            ).status_code
            == 401
        )
        assert (
            api.post(
                "/api/v1/auth/login/", {"email": student.email, "password": "Str0ng-Passw0rd!"}
            ).status_code
            == 401
        )


@pytest.mark.django_db
class TestPublicProfile:
    def test_hides_private_fields(self, student, other_student, login):
        data = login(student).get(public(other_student.profile.id)).data
        assert data["full_name"] == "Bob" and data["bio"] == "Loves Python"
        for private in (
            "email",
            "college_preference",
            "timezone",
            "role",
            "is_verified",
            "onboarding_completed",
            "user",
            "user_id",
        ):
            assert private not in data

    def test_unknown_id_404(self, student, login):
        resp = login(student).get(public(uuid.uuid4()))
        assert resp.status_code == 404
        assert resp.data["error"]["code"] == "NOT_FOUND"

    def test_deactivated_and_unverified_profiles_are_hidden(self, student, make_student, login):
        client = login(student)
        assert client.get(public(make_student(active=False).profile.id)).status_code == 404
        assert client.get(public(make_student(verified=False).profile.id)).status_code == 404

    def test_admin_can_view(self, admin_user, student, login):
        assert login(admin_user).get(public(student.profile.id)).status_code == 200

    def test_id_is_profile_id_not_user_id(self, student, other_student, login):
        assert login(student).get(public(other_student.id)).status_code == 404
