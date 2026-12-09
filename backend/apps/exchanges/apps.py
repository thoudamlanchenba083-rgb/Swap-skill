"""Exchanges app configuration."""

from django.apps import AppConfig


class ExchangesConfig(AppConfig):
    """AppConfig for exchanges."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.exchanges"
