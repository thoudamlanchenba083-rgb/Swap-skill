"""Business logic for registration, verification, password reset and token revocation."""

import hashlib
import secrets
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import AllowedCollegeDomain, EmailVerificationToken, User

TokenType = EmailVerificationToken.TokenType


# --- e-mail domain allow-list ------------------------------------------------
def get_allowed_domain(email: str) -> AllowedCollegeDomain | None:
    domain = email.rsplit("@", 1)[-1].strip().lower()
    return AllowedCollegeDomain.objects.filter(domain=domain, is_active=True).first()


# --- single-use tokens --------------------------------------------------------
def _hash(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def issue_token(user: User, token_type: str) -> str:
    """Create a new token, invalidating any unused earlier tokens of the same type."""
    ttl = (
        settings.EMAIL_VERIFICATION_TTL
        if token_type == TokenType.VERIFY_EMAIL
        else settings.PASSWORD_RESET_TTL
    )
    now = timezone.now()
    EmailVerificationToken.objects.filter(
        user=user, token_type=token_type, used_at__isnull=True
    ).update(used_at=now)
    raw = secrets.token_urlsafe(32)
    EmailVerificationToken.objects.create(
        user=user, token_hash=_hash(raw), token_type=token_type, expires_at=now + ttl
    )
    return raw


def _consume_token(raw: str, token_type: str) -> EmailVerificationToken:
    """Atomically mark a token as used. Raises ValidationError if invalid/expired/used."""
    invalid = ValidationError({"token": ["This link is invalid or has expired."]})
    token = (
        EmailVerificationToken.objects.select_for_update()
        .select_related("user")
        .filter(token_hash=_hash(raw or ""), token_type=token_type)
        .first()
    )
    if token is None or not token.is_usable:
        raise invalid
    token.used_at = timezone.now()
    token.save(update_fields=["used_at"])
    return token


def _link(path: str, raw_token: str) -> str:
    return f"{settings.FRONTEND_URL.rstrip('/')}{path}?{urlencode({'token': raw_token})}"


def _send(user: User, subject: str, body: str) -> None:
    # Send only after the surrounding transaction commits.
    transaction.on_commit(
        lambda: send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email])
    )


# --- registration & verification ----------------------------------------------
@transaction.atomic
def register_student(*, email: str, password: str, full_name: str) -> User:
    from apps.profiles.models import StudentProfile

    email = User.objects.normalize_email(email)
    domain = get_allowed_domain(email)
    if domain is None:
        raise ValidationError({"email": ["Please use an email from a supported college."]})
    if User.objects.filter(email__iexact=email).exists():
        raise ValidationError({"email": ["An account with this email already exists."]})

    user = User.objects.create_user(email=email, password=password, is_verified=False)
    StudentProfile.objects.create(user=user, full_name=full_name, college_name=domain.college_name)

    raw = issue_token(user, TokenType.VERIFY_EMAIL)
    _send(
        user,
        "Verify your SkillSwap email",
        f"Hi {full_name},\n\nConfirm your email to activate your account:\n"
        f"{_link('/verify-email', raw)}\n\nThis link expires in 24 hours.",
    )
    return user


@transaction.atomic
def verify_email(raw_token: str) -> User:
    token = _consume_token(raw_token, TokenType.VERIFY_EMAIL)
    user = token.user
    if not user.is_verified:
        user.is_verified = True
        user.save(update_fields=["is_verified", "updated_at"])
    return user


# --- password flows --------------------------------------------------------------
def request_password_reset(email: str) -> None:
    """Always succeeds from the caller's perspective (no account enumeration)."""
    user = User.objects.filter(
        email__iexact=User.objects.normalize_email(email), is_active=True
    ).first()
    if user is None:
        return
    with transaction.atomic():
        raw = issue_token(user, TokenType.PASSWORD_RESET)
        _send(
            user,
            "Reset your SkillSwap password",
            f"Use this link to choose a new password:\n{_link('/reset-password', raw)}\n\n"
            "It expires in 1 hour. If you did not request this, ignore this email.",
        )


@transaction.atomic
def confirm_password_reset(raw_token: str, new_password: str) -> None:
    token = _consume_token(raw_token, TokenType.PASSWORD_RESET)
    user = token.user
    try:
        validate_password(new_password, user)
    except Exception as exc:  # DjangoValidationError
        raise ValidationError({"password": list(getattr(exc, "messages", [str(exc)]))}) from exc
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])
    # Invalidate any other outstanding reset tokens and all sessions.
    EmailVerificationToken.objects.filter(
        user=user, token_type=TokenType.PASSWORD_RESET, used_at__isnull=True
    ).update(used_at=timezone.now())
    revoke_all_refresh_tokens(user)


@transaction.atomic
def change_password(user: User, current_password: str, new_password: str) -> None:
    if not user.check_password(current_password):
        raise ValidationError({"current_password": ["Current password is incorrect."]})
    try:
        validate_password(new_password, user)
    except Exception as exc:
        raise ValidationError({"new_password": list(getattr(exc, "messages", [str(exc)]))}) from exc
    user.set_password(new_password)
    user.save(update_fields=["password", "updated_at"])
    revoke_all_refresh_tokens(user)


# --- JWT helpers -----------------------------------------------------------------
def revoke_all_refresh_tokens(user: User) -> None:
    """Blacklist every outstanding refresh token of the user."""
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

    for outstanding in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=outstanding)


def blacklist_refresh_token(user: User, raw_refresh: str) -> None:
    """Blacklist one refresh token, checking that it belongs to ``user``."""
    from rest_framework.exceptions import PermissionDenied
    from rest_framework_simplejwt.exceptions import TokenError

    try:
        token = RefreshToken(raw_refresh)
    except TokenError as exc:
        raise ValidationError({"refresh": ["Invalid or expired refresh token."]}) from exc
    if str(token.get("user_id")) != str(user.id):
        raise PermissionDenied("This token does not belong to you.")
    try:
        token.blacklist()
    except TokenError as exc:
        raise ValidationError({"refresh": ["Invalid or expired refresh token."]}) from exc


@transaction.atomic
def deactivate_account(user: User) -> None:
    user.is_active = False
    user.save(update_fields=["is_active", "updated_at"])
    revoke_all_refresh_tokens(user)
