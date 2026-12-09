"""Moderation app configuration."""

from django.apps import AppConfig


class ModerationConfig(AppConfig):
    """AppConfig for moderation."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.moderation"
