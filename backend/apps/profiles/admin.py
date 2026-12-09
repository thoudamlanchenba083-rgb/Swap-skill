from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "college_name", "department", "avg_rating", "review_count")
    search_fields = ("full_name", "college_name", "user__email")
    list_filter = ("onboarding_completed", "college_preference")
    raw_id_fields = ("user",)
