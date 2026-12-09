from datetime import timedelta

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from conftest import PASSWORD

LOGIN = "/api/v1/auth/login/"
REFRESH = "/api/v1/auth/token/refresh/"
LOGOUT = "/api/v1/auth/logout/"
ME = "/api/v1/profiles/me/"


@pytest.mark.django_db
class TestLogin:
    def test_success_returns_tokens_and_user(self, api, student):
        resp = api.post(LOGIN, {"email": "alice@mit.edu", "password": PASSWORD})
        assert resp.status_code == 200
        assert resp.data["access"] and resp.data["refresh"]
        assert resp.data["user"]["email"] == "alice@mit.edu"
        assert resp.data["user"]["is_verified"] is True

    def test_email_is_case_insensitive(self, api, student):
        resp = api.post(LOGIN, {"email": "ALICE@MIT.EDU", "password": PASSWORD})
        # USERNAME_FIELD lookups are exact; the serializer must normalise.
        assert resp.status_code == 200

    def test_wrong_password(self, api, student):
        resp = api.post(LOGIN, {"email": "alice@mit.edu", "password": "wrong"})
        assert resp.status_code == 401
        assert resp.data["error"]["code"] == "UNAUTHORIZED"

    def test_unknown_email_same_response_as_wrong_password(self, api, student):
        a = api.post(LOGIN, {"email": "ghost@mit.edu", "password": "x"})
        b = api.post(LOGIN, {"email": "alice@mit.edu", "password": "x"})
        assert a.status_code == b.status_code == 401
        assert a.data == b.data

    def test_inactive_user_cannot_login(self, api, make_student):
        user = make_student(active=False)
        assert api.post(LOGIN, {"email": user.email, "password": PASSWORD}).status_code == 401

    def test_unverified_user_can_login_but_is_blocked_from_student_endpoints(
        self, api, make_student, login
    ):
        user = make_student(verified=False)
        client = login(user)
        assert client.tokens["user"]["is_verified"] is False
        assert client.get(ME).status_code == 403

    def test_missing_fields(self, api):
        assert api.post(LOGIN, {}).status_code == 400

    def test_login_rate_limited(self, api, student, settings, monkeypatch):
        from rest_framework.throttling import SimpleRateThrottle

        rates = {**settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"], "auth_login": "3/min"}
        monkeypatch.setattr(SimpleRateThrottle, "THROTTLE_RATES", rates)
        codes = [
            api.post(LOGIN, {"email": "alice@mit.edu", "password": "bad"}).status_code
            for _ in range(5)
        ]
        assert codes[:3] == [401, 401, 401]
        assert codes[3:] == [429, 429]


@pytest.mark.django_db
class TestTokens:
    def test_no_token_returns_401(self, api):
        assert api.get(ME).status_code == 401

    def test_garbage_token_returns_401(self, api):
        api.credentials(HTTP_AUTHORIZATION="Bearer abc.def.ghi")
        assert api.get(ME).status_code == 401

    def test_expired_access_token_returns_401(self, api, student):
        token = AccessToken.for_user(student)
        token.set_exp(lifetime=-timedelta(minutes=1))
        api.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        resp = api.get(ME)
        assert resp.status_code == 401
        assert resp.data["error"]["code"] == "UNAUTHORIZED"

    def test_refresh_rotates_and_old_refresh_is_blacklisted(self, api, student, login):
        old = login(student).tokens["refresh"]
        first = api.post(REFRESH, {"refresh": old})
        assert first.status_code == 200
        assert first.data["refresh"] != old
        assert api.post(REFRESH, {"refresh": old}).status_code == 401  # reuse rejected
        assert api.post(REFRESH, {"refresh": first.data["refresh"]}).status_code == 200

    def test_access_token_cannot_be_used_as_refresh(self, api, student, login):
        access = login(student).tokens["access"]
        assert api.post(REFRESH, {"refresh": access}).status_code == 401

    def test_logout_blacklists_refresh(self, api, student, login):
        client = login(student)
        refresh = client.tokens["refresh"]
        assert client.post(LOGOUT, {"refresh": refresh}).status_code == 200
        assert api.post(REFRESH, {"refresh": refresh}).status_code == 401

    def test_logout_requires_authentication(self, api, student, login):
        refresh = login(student).tokens["refresh"]
        assert api.post(LOGOUT, {"refresh": refresh}).status_code == 401

    def test_logout_invalid_refresh(self, api, student, login):
        assert login(student).post(LOGOUT, {"refresh": "junk"}).status_code == 400

    def test_cannot_logout_someone_elses_token(self, student, other_student, login):
        theirs = login(other_student).tokens["refresh"]
        resp = login(student).post(LOGOUT, {"refresh": theirs})
        assert resp.status_code == 403
        assert APIClient().post(REFRESH, {"refresh": theirs}).status_code == 200  # still valid

    def test_jwt_lifetimes(self, settings):
        assert settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"] == timedelta(minutes=15)
        assert settings.SIMPLE_JWT["ROTATE_REFRESH_TOKENS"] is True
        assert settings.SIMPLE_JWT["BLACKLIST_AFTER_ROTATION"] is True
