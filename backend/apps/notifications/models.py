"""Notifications models: Notification."""

import uuid

from django.conf import settings
from django.db import models


class Notification(models.Model):
    """Event notifications written from Phase 6+ and exposed in V2."""

    class Type(models.TextChoices):
        REQUEST_RECEIVED = "request_received", "Request Received"
        REQUEST_ACCEPTED = "request_accepted", "Request Accepted"
        REQUEST_REJECTED = "request_rejected", "Request Rejected"
        REQUEST_CANCELLED = "request_cancelled", "Request Cancelled"
        SESSION_PROPOSED = "session_proposed", "Session Proposed"
        SESSION_CONFIRMED = "session_confirmed", "Session Confirmed"
        SESSION_RESCHEDULED = "session_rescheduled", "Session Rescheduled"
        SESSION_CANCELLED = "session_cancelled", "Session Cancelled"
        SESSION_COMPLETED = "session_completed", "Session Completed"
        REVIEW_REMINDER = "review_reminder", "Review Reminder"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_notifications",
    )
    notification_type = models.CharField(max_length=32, choices=Type.choices)
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True, default="")
    reference_type = models.CharField(max_length=50, blank=True, default="")
    reference_id = models.UUIDField(null=True, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["recipient", "is_read", "-created_at"],
                name="idx_notif_recip_read_created",
            ),
        ]

    def __str__(self) -> str:
        return f"[{self.notification_type}] -> {self.recipient_id}"
