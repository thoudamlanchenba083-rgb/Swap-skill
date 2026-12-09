"""Admin registrations for scheduling."""

from django.contrib import admin

from .models import AvailabilitySlot, Session


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ("student", "day_of_week", "start_time_utc", "end_time_utc", "is_active")
    list_filter = ("day_of_week", "is_active")
    search_fields = ("student__email",)


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "exchange_request",
        "proposer",
        "start_time_utc",
        "duration_minutes",
        "mode",
        "status",
    )
    list_filter = ("status", "mode")
    search_fields = (
        "proposer__email",
        "exchange_request__sender__email",
        "exchange_request__receiver__email",
    )
