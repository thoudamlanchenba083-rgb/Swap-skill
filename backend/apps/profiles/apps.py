"""Profiles app configuration."""
from django.apps import AppConfig


class ProfilesConfig(AppConfig):
    """AppConfig for profiles."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.profiles"
