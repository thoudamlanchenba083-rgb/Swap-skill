"""Cache invalidation for GET /matches/ (docs/MATCHING_SPEC.md section 6).

Senders are referenced by model label so matching does not import other apps' modules at
import time. Review-driven rating changes are absorbed by the short cache TTL.
"""

from django.db.models.signals import post_delete, post_save

from .services import invalidate_matches


def _bump(*attrs):
    def handler(sender, instance, **kwargs):
        for attr in attrs:
            uid = getattr(instance, attr, None)
            if uid:
                invalidate_matches(uid)

    return handler


def connect():
    from django.apps import apps

    watched = {
        "skills.StudentSkill": ("student_id",),
        "scheduling.AvailabilitySlot": ("student_id",),
        "profiles.StudentProfile": ("user_id",),
        "moderation.UserBlock": ("blocker_id", "blocked_id"),
    }
    for label, attrs in watched.items():
        model = apps.get_model(label)
        handler = _bump(*attrs)
        post_save.connect(handler, sender=model, weak=False, dispatch_uid=f"matches-save-{label}")
        post_delete.connect(handler, sender=model, weak=False, dispatch_uid=f"matches-del-{label}")
