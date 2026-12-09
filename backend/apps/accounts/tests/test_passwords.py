import re

import pytest
from django.core import mail

from apps.accounts.models import User
from conftest import PASSWORD

RESET = "/api/v1/auth/password-reset/"
CONFIRM = "/api/v1/auth/password-reset/confirm/"
CHANGE = "/api/v1/auth/change-password/"
NEW = "An0ther-Str0ng-Pass!"


def _token():
    return re.search(r"token=([\w-]+)", mail.outbox[-1].body).group(1)


@pytest.mark.django_db
class TestPasswordReset:
    def test_uniform_response_for_known_and_unknown_email(self, api, student):
        known = api.post(RESET, {"email": "alice@mit.edu"})
        unknown = api.post(RESET, {"email": "nobody@mit.edu"})
        assert known.status_code == unknown.status_code == 200
        assert known.data == unknown.data
        assert len(mail.outbox) == 1  # only the real account got an email

    def test_reset_flow_changes_password_and_revokes_sessions(self, api, student, login):
        old_refresh = login(student).tokens["refresh"]
        api.post(RESET, {"email": "alice@mit.edu"})
        resp = api.post(CONFIRM, {"token": _token(), "password": NEW})
        assert resp.status_code == 200
        student.refresh_from_db()
        assert student.check_password(NEW)
        assert api.post("/api/v1/auth/token/refresh/", {"refresh": old_refresh}).status_code == 401
        assert (
            api.post("/api/v1/auth/login/", {"email": student.email, "password": NEW}).status_code
            == 200
        )

    def test_token_single_use(self, api, student):
        api.post(RESET, {"email": "alice@mit.edu"})
        token = _token()
        assert api.post(CONFIRM, {"token": token, "password": NEW}).status_code == 200
        assert (
            api.post(CONFIRM, {"token": token, "password": "Yet-An0ther-One!"}).status_code == 400
        )

    def test_new_request_invalidates_previous_token(self, api, student):
        api.post(RESET, {"email": "alice@mit.edu"})
        first = _token()
        api.post(RESET, {"email": "alice@mit.edu"})
        assert api.post(CONFIRM, {"token": first, "password": NEW}).status_code == 400
        assert api.post(CONFIRM, {"token": _token(), "password": NEW}).status_code == 200

    def test_weak_new_password_rejected_and_token_not_burned(self, api, student):
        api.post(RESET, {"email": "alice@mit.edu"})
        token = _token()
        assert api.post(CONFIRM, {"token": token, "password": "12345678"}).status_code == 400
        assert api.post(CONFIRM, {"token": token, "password": NEW}).status_code == 200

    def test_expired_token_rejected(self, api, student):
        from apps.accounts.models import EmailVerificationToken

        api.post(RESET, {"email": "alice@mit.edu"})
        EmailVerificationToken.objects.update(expires_at="2000-01-01T00:00:00Z")
        assert api.post(CONFIRM, {"token": _token(), "password": NEW}).status_code == 400

    def test_inactive_account_gets_no_email(self, api, make_student):
        user = make_student(active=False)
        api.post(RESET, {"email": user.email})
        assert mail.outbox == []


@pytest.mark.django_db
class TestChangePassword:
    def test_success_revokes_refresh_tokens(self, api, student, login):
        client = login(student)
        resp = client.post(CHANGE, {"current_password": PASSWORD, "new_password": NEW})
        assert resp.status_code == 200
        assert User.objects.get(pk=student.pk).check_password(NEW)
        assert (
            api.post(
                "/api/v1/auth/token/refresh/", {"refresh": client.tokens["refresh"]}
            ).status_code
            == 401
        )

    def test_wrong_current_password(self, student, login):
        resp = login(student).post(CHANGE, {"current_password": "nope", "new_password": NEW})
        assert resp.status_code == 400
        assert "current_password" in resp.data["error"]["details"]

    def test_weak_new_password(self, student, login):
        resp = login(student).post(CHANGE, {"current_password": PASSWORD, "new_password": "abc"})
        assert resp.status_code == 400

    def test_requires_authentication(self, api):
        assert api.post(CHANGE, {"current_password": "a", "new_password": "b"}).status_code == 401
