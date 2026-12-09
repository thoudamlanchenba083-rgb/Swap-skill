"""Shared error envelope (docs/ROLES_AND_PERMISSIONS.md §3).

{"error": {"code": "...", "message": "...", "details": {...}}}
"""

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def _first_message(details) -> str:
    if isinstance(details, dict):
        for value in details.values():
            return _first_message(value)
    if isinstance(details, (list, tuple)) and details:
        return _first_message(details[0])
    return str(details)


def api_exception_handler(exc, context):
    if isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()

    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(exc, exceptions.ValidationError):
        code = "VALIDATION_ERROR"
        details = response.data
        if isinstance(details, list):
            details = {"non_field_errors": details}
        message = "Validation failed: " + _first_message(details)
    else:
        code = {
            status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
            status.HTTP_403_FORBIDDEN: "FORBIDDEN",
            status.HTTP_404_NOT_FOUND: "NOT_FOUND",
            status.HTTP_405_METHOD_NOT_ALLOWED: "METHOD_NOT_ALLOWED",
            status.HTTP_429_TOO_MANY_REQUESTS: "THROTTLED",
        }.get(response.status_code, getattr(exc, "default_code", "error").upper())
        data = response.data
        message = (
            str(data.get("detail", _first_message(data))) if isinstance(data, dict) else str(data)
        )
        details = {}

    headers = {
        name: response[name] for name in ("Retry-After", "WWW-Authenticate") if name in response
    }
    return Response(
        {"error": {"code": code, "message": message, "details": details}},
        status=response.status_code,
        headers=headers,
    )
