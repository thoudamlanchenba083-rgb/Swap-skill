"""Scheduling models: AvailabilitySlot, Session."""

import uuid

from django.conf import settings
from django.db import models


class AvailabilitySlot(models.Model):
    """Weekly recurring availability window stored in UTC."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="availability_slots",
    )
    day_of_week = models.PositiveSmallIntegerField(help_text="0=Monday .. 6=Sunday")
    start_time_utc = models.TimeField()
    end_time_utc = models.TimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "availability_slots"
        ordering = ["day_of_week", "start_time_utc"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(day_of_week__gte=0, day_of_week__lte=6),
                name="chk_avail_day_of_week_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(start_time_utc__lt=models.F("end_time_utc")),
                name="chk_avail_start_before_end",
            ),
        ]
        indexes = [
            models.Index(
                fields=["student", "day_of_week", "is_active"], name="idx_avail_student_day_active"
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.student.email} day={self.day_of_week} {self.start_time_utc}-{self.end_time_utc}"
        )


class Session(models.Model):
    """Booked learning session tied to an accepted exchange request."""

    class Mode(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"

    class Status(models.TextChoices):
        PROPOSED = "proposed", "Proposed"
        CONFIRMED = "confirmed", "Confirmed"
        RESCHEDULED = "rescheduled", "Rescheduled"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exchange_request = models.ForeignKey(
        "exchanges.ExchangeRequest",
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    proposer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="proposed_sessions",
    )
    start_time_utc = models.DateTimeField(db_index=True)
    duration_minutes = models.PositiveIntegerField(default=60)
    end_time_utc = models.DateTimeField()
    mode = models.CharField(max_length=16, choices=Mode.choices, default=Mode.ONLINE)
    meeting_link = models.URLField(max_length=500, blank=True, default="")
    location = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PROPOSED,
        db_index=True,
    )
    confirmed_by_sender = models.BooleanField(default=False)
    confirmed_by_receiver = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "sessions"
        ordering = ["start_time_utc"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_minutes__gt=0),
                name="chk_session_duration_pos",
            ),
            models.CheckConstraint(
                condition=models.Q(end_time_utc__gt=models.F("start_time_utc")),
                name="chk_session_end_after_start",
            ),
            models.CheckConstraint(
                condition=models.Q(mode__in=["online", "offline"]),
                name="chk_session_mode_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=["proposed", "confirmed", "rescheduled", "cancelled", "completed"]
                ),
                name="chk_session_status_valid",
            ),
        ]
        indexes = [
            models.Index(fields=["exchange_request", "status"], name="idx_session_req_status"),
            models.Index(fields=["status", "start_time_utc"], name="idx_session_status_start"),
        ]

    def __str__(self) -> str:
        return f"Session {self.id} ({self.status} @ {self.start_time_utc})"
