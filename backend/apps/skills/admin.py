from django.contrib import admin

from .models import Skill, SkillCategory, StudentSkill


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "normalized_name")
    list_filter = ("category",)
    search_fields = ("name", "normalized_name")


@admin.register(StudentSkill)
class StudentSkillAdmin(admin.ModelAdmin):
    list_display = ("student", "skill", "skill_type", "proficiency_level")
    list_filter = ("skill_type",)
