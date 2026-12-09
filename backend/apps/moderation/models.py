"""Moderation models: UserBlock, ModerationReport."""

import uuid

from django.conf import settings
from django.db import models


class UserBlock(models.Model):
    """Directional block excluding both parties from discovery, matching, and requests."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    blocker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blocked_users",
    )
    blocked = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blocked_by_users",
    )
    reason = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_blocks"
        constraints = [
            models.UniqueConstraint(
                fields=["blocker", "blocked"],
                name="uq_user_block_pair",
            ),
            models.CheckConstraint(
                condition=~models.Q(blocker=models.F("blocked")),
                name="chk_block_no_self_block",
            ),
        ]
        indexes = [
            models.Index(fields=["blocker"], name="idx_ub_blocker"),
            models.Index(fields=["blocked"], name="idx_ub_blocked"),
        ]

    def __str__(self) -> str:
        return f"{self.blocker_id} blocked {self.blocked_id}"


class ModerationReport(models.Model):
    """Abuse reports targeting a user or review for administrator triage."""

    class TargetType(models.TextChoices):
        USER = "user", "User"
        REVIEW = "review", "Review"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        UNDER_REVIEW = "under_review", "Under Review"
        RESOLVED = "resolved", "Resolved"
        DISMISSED = "dismissed", "Dismissed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submitted_reports",
    )
    target_type = models.CharField(max_length=16, choices=TargetType.choices)
    reported_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports_against",
    )
    reported_review = models.ForeignKey(
        "reviews.Review",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="moderation_reports",
    )
    reason = models.CharField(max_length=100)
    details = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_moderation_reports",
    )
    resolution_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "moderation_reports"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(target_type__in=["user", "review"]),
                name="chk_mod_target_type_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["open", "under_review", "resolved", "dismissed"]),
                name="chk_mod_status_valid",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(target_type="user", reported_user__isnull=False)
                    | models.Q(target_type="review", reported_review__isnull=False)
                ),
                name="chk_mod_target_ref_present",
            ),
        ]

    def __str__(self) -> str:
        return f"Report {self.id} ({self.target_type}: {self.status})"
