"""Scheduling app configuration."""

from django.apps import AppConfig


class SchedulingConfig(AppConfig):
    """AppConfig for scheduling."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.scheduling"
