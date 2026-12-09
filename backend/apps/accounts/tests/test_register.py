import re

import pytest
from django.core import mail

from apps.accounts.models import EmailVerificationToken, User
from apps.profiles.models import StudentProfile

URL = "/api/v1/auth/register/"
GOOD = {"email": "New.User@MIT.edu", "password": "Str0ng-Passw0rd!", "full_name": "New User"}


@pytest.mark.django_db
class TestRegister:
    def test_success_creates_unverified_user_profile_and_email(self, api, domain):
        resp = api.post(URL, GOOD)
        assert resp.status_code == 201
        user = User.objects.get(email="new.user@mit.edu")  # normalised to lower-case
        assert user.is_verified is False
        assert user.role == "student"
        profile = StudentProfile.objects.get(user=user)
        assert profile.college_name == "MIT"
        assert (
            EmailVerificationToken.objects.filter(user=user, token_type="verify_email").count() == 1
        )
        assert len(mail.outbox) == 1
        assert "/verify-email?token=" in mail.outbox[0].body

    def test_no_tokens_returned_on_register(self, api, domain):
        resp = api.post(URL, GOOD)
        assert "access" not in resp.data and "refresh" not in resp.data

    def test_non_allow_listed_domain_rejected(self, api, domain):
        resp = api.post(URL, {**GOOD, "email": "x@gmail.com"})
        assert resp.status_code == 400
        assert resp.data["error"]["code"] == "VALIDATION_ERROR"
        assert "email" in resp.data["error"]["details"]
        assert not User.objects.exists()

    def test_inactive_domain_rejected(self, api, domain):
        domain.is_active = False
        domain.save()
        assert api.post(URL, GOOD).status_code == 400

    def test_subdomain_is_not_implicitly_allowed(self, api, domain):
        assert api.post(URL, {**GOOD, "email": "x@evil.mit.edu"}).status_code == 400

    def test_duplicate_email_rejected_case_insensitively(self, api, domain, student):
        resp = api.post(URL, {**GOOD, "email": "ALICE@mit.edu"})
        assert resp.status_code == 400
        assert "email" in resp.data["error"]["details"]
        assert User.objects.filter(email__iexact="alice@mit.edu").count() == 1

    @pytest.mark.parametrize("password", ["short1!", "password", "12345678"])
    def test_weak_passwords_rejected(self, api, domain, password):
        resp = api.post(URL, {**GOOD, "password": password})
        assert resp.status_code == 400

    @pytest.mark.parametrize("missing", ["email", "password", "full_name"])
    def test_required_fields(self, api, domain, missing):
        data = {k: v for k, v in GOOD.items() if k != missing}
        assert api.post(URL, data).status_code == 400

    def test_blank_full_name_rejected(self, api, domain):
        assert api.post(URL, {**GOOD, "full_name": "   "}).status_code == 400

    def test_stale_authorization_header_does_not_block_registration(self, api, domain):
        api.credentials(HTTP_AUTHORIZATION="Bearer not-a-real-token")
        assert api.post(URL, GOOD).status_code == 201

    def test_rate_limited(self, api, domain, settings, monkeypatch):
        from rest_framework.throttling import SimpleRateThrottle

        rates = {**settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"], "auth_register": "2/hour"}
        monkeypatch.setattr(SimpleRateThrottle, "THROTTLE_RATES", rates)
        codes = [api.post(URL, {**GOOD, "email": f"u{i}@mit.edu"}).status_code for i in range(4)]
        assert codes[:2] == [201, 201]
        assert 429 in codes
        resp = api.post(URL, {**GOOD, "email": "u9@mit.edu"})
        assert resp.data["error"]["code"] == "THROTTLED"


@pytest.mark.django_db
class TestVerifyEmail:
    def _token(self, api, domain):
        api.post(URL, GOOD)
        return re.search(r"token=([\w-]+)", mail.outbox[0].body).group(1)

    def test_verify_marks_user_verified(self, api, domain):
        token = self._token(api, domain)
        resp = api.post("/api/v1/auth/verify-email/", {"token": token})
        assert resp.status_code == 200
        assert User.objects.get(email="new.user@mit.edu").is_verified is True

    def test_token_is_single_use(self, api, domain):
        token = self._token(api, domain)
        assert api.post("/api/v1/auth/verify-email/", {"token": token}).status_code == 200
        assert api.post("/api/v1/auth/verify-email/", {"token": token}).status_code == 400

    def test_expired_token_rejected(self, api, domain):
        token = self._token(api, domain)
        EmailVerificationToken.objects.update(expires_at="2000-01-01T00:00:00Z")
        assert api.post("/api/v1/auth/verify-email/", {"token": token}).status_code == 400
        assert User.objects.get(email="new.user@mit.edu").is_verified is False

    def test_garbage_token_rejected(self, api, domain):
        assert api.post("/api/v1/auth/verify-email/", {"token": "nope"}).status_code == 400

    def test_raw_token_not_stored(self, api, domain):
        token = self._token(api, domain)
        assert not EmailVerificationToken.objects.filter(token_hash=token).exists()

    def test_password_reset_token_cannot_verify_email(self, api, domain):
        from apps.accounts import services

        self._token(api, domain)
        user = User.objects.get(email="new.user@mit.edu")
        raw = services.issue_token(user, "password_reset")
        assert api.post("/api/v1/auth/verify-email/", {"token": raw}).status_code == 400
