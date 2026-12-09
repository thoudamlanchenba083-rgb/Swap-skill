"""Business logic for the exchange request workflow (Phase 6, FR-06.1 to FR-06.5).

Views stay thin and call into this module. Other apps must import from here only
(never from views or serializers).

State machine (terminal states are final)::

    pending -> accepted     (receiver only)
    pending -> rejected     (receiver only)
    pending -> cancelled    (sender only)
"""

from __future__ import annotations

from dataclasses import dataclass

from django.db import IntegrityError, transaction
from django.db.models import Q, QuerySet
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from .models import ExchangeRequest, ExchangeRequestSkill

Status = ExchangeRequest.Status
Direction = ExchangeRequestSkill.Direction

MAX_SKILLS_PER_REQUEST = 10


@dataclass(frozen=True)
class ActionRule:
    """Describes one PATCH action: who may do it, where it leads, who gets notified."""

    target_status: str
    actor_role: str  # "sender" or "receiver"
    notification_type: str
    notify_role: str  # the party that did NOT perform the action
    title: str


def _rules() -> dict[str, ActionRule]:
    from apps.notifications.models import Notification

    t = Notification.Type
    return {
        "accept": ActionRule(
            Status.ACCEPTED, "receiver", t.REQUEST_ACCEPTED, "sender", "Request accepted"
        ),
        "reject": ActionRule(
            Status.REJECTED, "receiver", t.REQUEST_REJECTED, "sender", "Request rejected"
        ),
        "cancel": ActionRule(
            Status.CANCELLED, "sender", t.REQUEST_CANCELLED, "receiver", "Request cancelled"
        ),
    }


ACTIONS = ("accept", "reject", "cancel")


# --------------------------------------------------------------------------- helpers
def _display_name(user) -> str:
    profile = getattr(user, "profile", None)
    return (profile.full_name if profile else "") or user.email


def _notify(*, recipient, actor, notification_type, title, body, exchange_request) -> None:
    """Write a notifications row (FR-06.5). Imported lazily so apps stay decoupled."""
    from apps.notifications.models import Notification

    Notification.objects.create(
        recipient=recipient,
        actor=actor,
        notification_type=notification_type,
        title=title,
        body=body,
        reference_type="exchange_request",
        reference_id=exchange_request.id,
    )


def _is_blocked(a, b) -> bool:
    """True if either user has blocked the other (FR-11.1)."""
    from apps.moderation.models import UserBlock

    return UserBlock.objects.filter(Q(blocker=a, blocked=b) | Q(blocker=b, blocked=a)).exists()


def _get_receiver(sender, receiver_id):
    from apps.accounts.models import User

    if str(receiver_id) == str(sender.id):
        raise ValidationError({"receiver_id": "You cannot send an exchange request to yourself."})
    receiver = (
        User.objects.select_related("profile")
        .filter(
            pk=receiver_id,
            role=User.Role.STUDENT,
            is_active=True,
            is_verified=True,
            profile__isnull=False,
        )
        .first()
    )
    if receiver is None:
        raise ValidationError({"receiver_id": "Receiver not found."})
    return receiver


def _validate_skills(sender, receiver, entries: list[dict]) -> list[tuple]:
    """Return [(Skill, direction)] after checking existence, duplicates and ownership.

    ``sender_teaches`` skills must be offered by the sender; ``receiver_teaches`` skills
    must be offered by the receiver, so a request can never promise teaching that the
    teacher has not listed.
    """
    from apps.skills.models import Skill, SkillType, StudentSkill

    if not entries:
        raise ValidationError({"exchange_request_skills": "At least one skill is required."})
    if len(entries) > MAX_SKILLS_PER_REQUEST:
        raise ValidationError(
            {"exchange_request_skills": f"At most {MAX_SKILLS_PER_REQUEST} skills are allowed."}
        )

    seen = set()
    for entry in entries:
        key = (entry["skill_id"], entry["direction"])
        if key in seen:
            raise ValidationError(
                {"exchange_request_skills": "Duplicate skill and direction entries."}
            )
        seen.add(key)

    skill_ids = {e["skill_id"] for e in entries}
    skills = {s.id: s for s in Skill.objects.filter(id__in=skill_ids)}
    missing = skill_ids - skills.keys()
    if missing:
        raise ValidationError({"exchange_request_skills": "One or more skills do not exist."})

    offered = set(
        StudentSkill.objects.filter(
            student__in=[sender, receiver],
            skill_id__in=skill_ids,
            skill_type=SkillType.OFFERED,
        ).values_list("student_id", "skill_id")
    )
    result = []
    for entry in entries:
        skill = skills[entry["skill_id"]]
        direction = entry["direction"]
        teacher, who = (
            (sender, "You do not")
            if direction == Direction.SENDER_TEACHES
            else (receiver, "The receiver does not")
        )
        if (teacher.id, skill.id) not in offered:
            raise ValidationError({"exchange_request_skills": f"{who} offer '{skill.name}'."})
        result.append((skill, direction))
    return result


def _pending_between(a, b) -> bool:
    return (
        ExchangeRequest.objects.filter(
            status=Status.PENDING,
        )
        .filter(Q(sender=a, receiver=b) | Q(sender=b, receiver=a))
        .exists()
    )


# ------------------------------------------------------------------------- queries
def _base_queryset() -> QuerySet[ExchangeRequest]:
    return ExchangeRequest.objects.select_related(
        "sender__profile", "receiver__profile"
    ).prefetch_related("request_skills__skill")


def list_requests(user, box: str | None = None, status: str | None = None) -> QuerySet:
    """Requests the caller sent and/or received, newest first."""
    if box == "sent":
        scope = Q(sender=user)
    elif box == "received":
        scope = Q(receiver=user)
    else:
        scope = Q(sender=user) | Q(receiver=user)
    qs = _base_queryset().filter(scope)
    if status:
        qs = qs.filter(status=status)
    return qs.order_by("-created_at", "-id")


def get_request_for_user(pk, user) -> ExchangeRequest:
    """Fetch one request; participants and admins only (403 otherwise, 404 if missing)."""
    try:
        obj = _base_queryset().get(pk=pk)
    except ExchangeRequest.DoesNotExist as err:
        raise NotFound("Exchange request not found.") from err
    is_admin = user.role == "admin" or user.is_superuser
    if not is_admin and user.id not in (obj.sender_id, obj.receiver_id):
        raise PermissionDenied("Only participants may access this resource.")
    return obj


# ------------------------------------------------------------------------ mutations
def create_request(*, sender, receiver_id, message: str, entries: list[dict]) -> ExchangeRequest:
    """Create a pending request, its skill rows and a notification, atomically."""
    receiver = _get_receiver(sender, receiver_id)
    if _is_blocked(sender, receiver):
        raise ValidationError({"receiver_id": "You cannot send a request to this student."})
    skills = _validate_skills(sender, receiver, entries)

    try:
        with transaction.atomic():
            if _pending_between(sender, receiver):
                raise ValidationError(
                    {"receiver_id": "A pending request already exists between you two."}
                )
            req = ExchangeRequest.objects.create(
                sender=sender, receiver=receiver, message=(message or "").strip()
            )
            ExchangeRequestSkill.objects.bulk_create(
                [
                    ExchangeRequestSkill(request=req, skill=skill, direction=direction)
                    for skill, direction in skills
                ]
            )
            from apps.notifications.models import Notification

            _notify(
                recipient=receiver,
                actor=sender,
                notification_type=Notification.Type.REQUEST_RECEIVED,
                title="New exchange request",
                body=f"{_display_name(sender)} sent you a skill exchange request.",
                exchange_request=req,
            )
    except IntegrityError as err:  # lost a race against the uq_exchange_pending_pair index
        raise ValidationError(
            {"receiver_id": "A pending request already exists between you two."}
        ) from err
    return _base_queryset().get(pk=req.pk)


def apply_action(*, request_id, actor, action: str) -> ExchangeRequest:
    """Apply accept / reject / cancel under a row lock.

    Order of checks: unknown action (400) -> not found (404) -> not a participant or
    wrong party (403) -> request no longer pending (400).
    """
    rules = _rules()
    rule = rules.get(action)
    if rule is None:
        raise ValidationError({"action": f"Unknown action. Use one of: {', '.join(ACTIONS)}."})

    with transaction.atomic():
        try:
            req = (
                ExchangeRequest.objects.select_for_update(of=("self",))
                .select_related("sender__profile", "receiver__profile")
                .get(pk=request_id)
            )
        except ExchangeRequest.DoesNotExist as err:
            raise NotFound("Exchange request not found.") from err

        if actor.id not in (req.sender_id, req.receiver_id):
            raise PermissionDenied("Only participants may access this resource.")
        required_id = req.receiver_id if rule.actor_role == "receiver" else req.sender_id
        if actor.id != required_id:
            raise PermissionDenied(f"Only the {rule.actor_role} can {action} this request.")
        if req.status != Status.PENDING:
            raise ValidationError(
                {"status": f"Request is already {req.status}; no further transitions allowed."}
            )

        req.status = rule.target_status
        if action in ("accept", "reject"):
            req.responded_at = timezone.now()
        req.save(update_fields=["status", "responded_at", "updated_at"])

        recipient = req.sender if rule.notify_role == "sender" else req.receiver
        _notify(
            recipient=recipient,
            actor=actor,
            notification_type=rule.notification_type,
            title=rule.title,
            body=f"{_display_name(actor)} {rule.target_status} the exchange request.",
            exchange_request=req,
        )
    return _base_queryset().get(pk=req.pk)
