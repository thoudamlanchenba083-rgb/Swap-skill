"""Development Django settings."""
from .base import *  # noqa: F401, F403

DEBUG = env("DJANGO_DEBUG", default=True)  # noqa: F405
ALLOWED_HOSTS = env("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1", "testserver"])  # noqa: F405

EMAIL_BACKEND = env(  # noqa: F405
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)
