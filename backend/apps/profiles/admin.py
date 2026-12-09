"""Admin registration for profiles."""
from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "college_name", "avg_rating", "review_count", "onboarding_completed")
    list_filter = ("college_preference", "onboarding_completed")
    search_fields = ("full_name", "user__email", "college_name")
