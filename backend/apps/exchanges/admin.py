"""Admin registrations for exchanges."""

from django.contrib import admin

from .models import ExchangeRequest, ExchangeRequestSkill


class ExchangeRequestSkillInline(admin.TabularInline):
    model = ExchangeRequestSkill
    extra = 0


@admin.register(ExchangeRequest)
class ExchangeRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "sender", "receiver", "status", "created_at", "responded_at")
    list_filter = ("status",)
    search_fields = ("sender__email", "receiver__email")
    inlines = [ExchangeRequestSkillInline]


@admin.register(ExchangeRequestSkill)
class ExchangeRequestSkillAdmin(admin.ModelAdmin):
    list_display = ("request", "skill", "direction", "created_at")
    list_filter = ("direction",)
