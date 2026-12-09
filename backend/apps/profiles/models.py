"""Profiles models: StudentProfile."""
import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models


class StudentProfile(models.Model):
    """Student profile holding public and private account metadata."""

    class CollegePreference(models.TextChoices):
        ANY = "any", "Any College"
        SAME_COLLEGE = "same_college", "Same College Only"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    full_name = models.CharField(max_length=150, db_index=True)
    college_name = models.CharField(max_length=255, blank=True, default="", db_index=True)
    department = models.CharField(max_length=150, blank=True, default="")
    graduation_year = models.PositiveSmallIntegerField(null=True, blank=True)
    bio = models.TextField(blank=True, default="")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    college_preference = models.CharField(
        max_length=20,
        choices=CollegePreference.choices,
        default=CollegePreference.ANY,
    )
    timezone = models.CharField(max_length=64, default="UTC")
    avg_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal("0.00"),
        db_index=True,
    )
    review_count = models.PositiveIntegerField(default=0)
    onboarding_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_profiles"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(college_preference__in=["any", "same_college"]),
                name="chk_profile_college_pref_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(avg_rating__gte=Decimal("0.00"), avg_rating__lte=Decimal("5.00")),
                name="chk_profile_avg_rating_bounds",
            ),
        ]
        indexes = [
            models.Index(fields=["college_name", "avg_rating"], name="idx_profile_college_rating"),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.user.email})"
