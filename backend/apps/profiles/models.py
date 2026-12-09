import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class StudentProfile(models.Model):
    class CollegePreference(models.TextChoices):
        ANY = "any", "Any college"
        SAME_COLLEGE = "same_college", "Same college only"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    full_name = models.CharField(max_length=150)
    college_name = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=150, blank=True)
    graduation_year = models.PositiveSmallIntegerField(null=True, blank=True)
    bio = models.TextField(max_length=1000, blank=True)
    avatar_url = models.CharField(max_length=500, blank=True)
    college_preference = models.CharField(
        max_length=20, choices=CollegePreference.choices, default=CollegePreference.ANY
    )
    timezone = models.CharField(max_length=64, default="UTC")
    # Maintained by the reviews app (Phase 8); read by matching factor R.
    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count = models.PositiveIntegerField(default=0)
    onboarding_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "student_profiles"
        constraints = [
            models.CheckConstraint(
                condition=Q(avg_rating__gte=0) & Q(avg_rating__lte=5),
                name="profile_avg_rating_range",
            ),
            models.CheckConstraint(
                condition=Q(college_preference__in=["any", "same_college"]),
                name="profile_college_pref_valid",
            ),
        ]

    def __str__(self):
        return self.full_name
