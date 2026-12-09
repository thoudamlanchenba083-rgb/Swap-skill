"""Admin registrations for moderation."""

from django.contrib import admin

from .models import ModerationReport, UserBlock


@admin.register(UserBlock)
class UserBlockAdmin(admin.ModelAdmin):
    list_display = ("blocker", "blocked", "reason", "created_at")
    search_fields = ("blocker__email", "blocked__email")


@admin.register(ModerationReport)
class ModerationReportAdmin(admin.ModelAdmin):
    list_display = ("id", "target_type", "reporter", "reason", "status", "created_at")
    list_filter = ("target_type", "status")
    search_fields = ("reporter__email", "reason")
