"""Notifications app configuration."""

from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    """AppConfig for notifications."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notifications"
