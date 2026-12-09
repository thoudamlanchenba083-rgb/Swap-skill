from django.core.files.storage import default_storage

from .models import StudentProfile
from .validators import process_avatar

_AVATAR_PREFIX = "avatars"


def set_avatar(profile: StudentProfile, upload) -> StudentProfile:
    content, _ = process_avatar(upload)
    old_url = profile.avatar_url
    path = default_storage.save(f"{_AVATAR_PREFIX}/{profile.user_id}/{content.name}", content)
    profile.avatar_url = default_storage.url(path)
    profile.save(update_fields=["avatar_url", "updated_at"])
    _delete_stored_avatar(profile, old_url)
    return profile


def _delete_stored_avatar(profile: StudentProfile, url: str) -> None:
    if not url:
        return
    name = url.rsplit("/", 1)[-1]
    path = f"{_AVATAR_PREFIX}/{profile.user_id}/{name}"
    if default_storage.exists(path):
        default_storage.delete(path)


def get_visible_profile(profile_id):
    """Profile a student may view: active, verified student accounts only.

    TODO (Track 1 moderation base): also return None when a block exists between the
    caller and the owner (matrix: blocked -> 404).
    """
    return (
        StudentProfile.objects.select_related("user")
        .filter(pk=profile_id, user__is_active=True, user__is_verified=True, user__role="student")
        .first()
    )
