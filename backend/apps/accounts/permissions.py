"""Permission classes and auth helpers shared by every track.

See docs/ROLES_AND_PERMISSIONS.md §2. Unauthenticated requests get 401 (DRF returns 401
because JWTAuthentication supplies a WWW-Authenticate header); authenticated but
disallowed requests get 403.
"""

from rest_framework.exceptions import NotAuthenticated, PermissionDenied
from rest_framework.permissions import BasePermission


def _is_active_verified_student(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and user.is_active
        and user.is_verified
        and user.role == "student"
    )


def get_current_student(request):
    """Return the caller's StudentProfile or raise 401/403."""
    user = request.user
    if not user or not user.is_authenticated:
        raise NotAuthenticated()
    if not _is_active_verified_student(user):
        raise PermissionDenied("A verified student account is required.")
    profile = getattr(user, "profile", None)
    if profile is None:
        raise PermissionDenied("Student profile not found.")
    return profile


class IsStudent(BasePermission):
    """Authenticated, active, e-mail-verified student."""

    message = "A verified student account is required."

    def has_permission(self, request, view):
        return _is_active_verified_student(request.user)


class IsAdmin(BasePermission):
    message = "Administrator access required."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.role == "admin" or user.is_superuser))


class IsOwner(BasePermission):
    """Object-level: the object belongs to the caller.

    Checks, in order: ``obj.user_id``, ``obj.student_id`` and finally ``obj.id`` (for
    user/profile objects).
    """

    message = "You do not have permission to access this resource."

    def has_object_permission(self, request, view, obj):
        uid = request.user.id
        for attr in ("user_id", "student_id"):
            if hasattr(obj, attr):
                return getattr(obj, attr) == uid
        return getattr(obj, "id", None) == uid


class IsParticipant(BasePermission):
    """Object-level check restricting access to exchange or session participants."""

    message = "Only participants may access this resource."

    def has_object_permission(self, request, view, obj) -> bool:
        user_id = request.user.id
        if hasattr(obj, "sender_id") and hasattr(obj, "receiver_id"):
            return user_id in (obj.sender_id, obj.receiver_id)
        if hasattr(obj, "exchange_request"):
            req = obj.exchange_request
            return user_id in (req.sender_id, req.receiver_id)
        return False
