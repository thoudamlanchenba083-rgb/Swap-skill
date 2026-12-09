"""Admin registrations for skills."""

from django.contrib import admin

from .models import Skill, SkillCategory, StudentSkill


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "created_at")
    list_filter = ("is_active",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "normalized_name", "category", "created_at")
    list_filter = ("category",)
    search_fields = ("name", "normalized_name")
    readonly_fields = ("normalized_name",)


@admin.register(StudentSkill)
class StudentSkillAdmin(admin.ModelAdmin):
    list_display = ("student", "skill", "skill_type", "proficiency_level", "created_at")
    list_filter = ("skill_type", "proficiency_level")
    search_fields = ("student__email", "skill__name")
