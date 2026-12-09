"""Exchanges models: ExchangeRequest, ExchangeRequestSkill."""

import uuid

from django.conf import settings
from django.db import models


class ExchangeRequest(models.Model):
    """Skill exchange proposal with strict state machine constraints."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_exchange_requests",
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_exchange_requests",
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    message = models.TextField(blank=True, default="")
    responded_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "exchange_requests"
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(sender=models.F("receiver")),
                name="chk_exchange_sender_not_receiver",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["pending", "accepted", "rejected", "cancelled"]),
                name="chk_exchange_status_valid",
            ),
            models.UniqueConstraint(
                fields=["sender", "receiver"],
                condition=models.Q(status="pending"),
                name="uq_exchange_pending_pair",
            ),
        ]
        indexes = [
            models.Index(fields=["sender", "status"], name="idx_er_sender_status"),
            models.Index(fields=["receiver", "status"], name="idx_er_receiver_status"),
        ]

    def __str__(self) -> str:
        return f"{self.sender.email} -> {self.receiver.email} ({self.status})"


class ExchangeRequestSkill(models.Model):
    """Skills and teaching direction proposed inside an ExchangeRequest."""

    class Direction(models.TextChoices):
        SENDER_TEACHES = "sender_teaches", "Sender Teaches"
        RECEIVER_TEACHES = "receiver_teaches", "Receiver Teaches"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        ExchangeRequest,
        on_delete=models.CASCADE,
        related_name="request_skills",
    )
    skill = models.ForeignKey(
        "skills.Skill",
        on_delete=models.PROTECT,
        related_name="exchange_request_entries",
    )
    direction = models.CharField(max_length=24, choices=Direction.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "exchange_request_skills"
        constraints = [
            models.UniqueConstraint(
                fields=["request", "skill", "direction"],
                name="uq_exchange_request_skill_dir",
            ),
            models.CheckConstraint(
                condition=models.Q(direction__in=["sender_teaches", "receiver_teaches"]),
                name="chk_ers_direction_valid",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.request_id}: {self.skill.name} ({self.direction})"
