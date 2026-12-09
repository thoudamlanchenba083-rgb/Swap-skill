"""Accounts models: custom User, AllowedCollegeDomain, EmailVerificationToken."""
import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models.functions import Lower


class UserManager(BaseUserManager):
    """Custom user manager using email as the unique login identifier."""

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        """Create and save a regular student user."""
        if not email:
            raise ValueError("Email address is required.")
        normalized_email = self.normalize_email(email).strip().lower()
        extra_fields.setdefault("role", User.Role.STUDENT)
        user = self.model(email=normalized_email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        """Create and save a superuser/administrator."""
        extra_fields.setdefault("role", User.Role.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_verified", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email=email, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user account with email login and role-based access."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        ADMIN = "admin", "Administrator"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, max_length=255)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT, db_index=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        db_table = "users"
        constraints = [
            models.UniqueConstraint(Lower("email"), name="uq_users_email_lower"),
            models.CheckConstraint(
                condition=models.Q(role__in=["student", "admin"]),
                name="chk_users_role_valid",
            ),
        ]
        indexes = [
            models.Index(fields=["role", "is_active", "is_verified"], name="idx_users_role_active_ver"),
        ]

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.email


class AllowedCollegeDomain(models.Model):
    """Allow-listed institutional email domains permitted for student signup."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    domain = models.CharField(max_length=255, unique=True)
    college_name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "allowed_college_domains"
        ordering = ["college_name"]

    def save(self, *args, **kwargs):
        if self.domain:
            self.domain = self.domain.strip().lower().lstrip("@")
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.college_name} ({self.domain})"


class EmailVerificationToken(models.Model):
    """Single-use verification and password reset tokens."""

    class TokenType(models.TextChoices):
        VERIFY_EMAIL = "verify_email", "Verify Email"
        PASSWORD_RESET = "password_reset", "Password Reset"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verification_tokens")
    token_hash = models.CharField(max_length=128, unique=True)
    token_type = models.CharField(max_length=32, choices=TokenType.choices)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "email_verification_tokens"
        indexes = [
            models.Index(fields=["user", "token_type"], name="idx_evt_user_type"),
            models.Index(fields=["expires_at"], name="idx_evt_expires_at"),
        ]

    def __str__(self) -> str:
        return f"{self.token_type} for {self.user.email}"
