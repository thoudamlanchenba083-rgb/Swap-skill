"""Shared Day-0 permission classes and current-student helper."""
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission


def get_current_student(request):
    """Return the authenticated, verified student's profile or raise PermissionDenied."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        raise PermissionDenied("Authentication is required.")
    if not user.is_active or not user.is_verified:
        raise PermissionDenied("Verified active student account is required.")
    if user.role != "student":
        raise PermissionDenied("Only student accounts may access this resource.")
    profile = getattr(user, "profile", None)
    if profile is None:
        raise PermissionDenied("Student profile does not exist.")
    return profile


class IsStudent(BasePermission):
    """Allow access only to active, verified student accounts."""

    message = "Verified active student account required."

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.is_verified
            and user.role == "student"
        )


class IsAdmin(BasePermission):
    """Allow access only to administrator accounts."""

    message = "Administrator privileges required."

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and (user.role == "admin" or user.is_superuser)
        )


class IsOwner(BasePermission):
    """Object-level check restricting mutation/access to the owning user."""

    message = "You do not have permission to access this resource."

    def has_object_permission(self, request, view, obj) -> bool:
        user_id = request.user.id
        if hasattr(obj, "user_id"):
            return obj.user_id == user_id
        if hasattr(obj, "student_id"):
            return obj.student_id == user_id
        if hasattr(obj, "blocker_id"):
            return obj.blocker_id == user_id
        return getattr(obj, "id", None) == user_id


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
