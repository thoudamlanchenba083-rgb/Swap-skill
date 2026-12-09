"""Reviews app configuration."""

from django.apps import AppConfig


class ReviewsConfig(AppConfig):
    """AppConfig for reviews."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.reviews"
