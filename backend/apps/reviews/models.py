"""Reviews models: Review."""

import uuid

from django.conf import settings
from django.db import models


class Review(models.Model):
    """Post-session rating and comment with strict one-per-participant constraint."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        "scheduling.Session",
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews_given",
    )
    reviewee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews_received",
    )
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reviews"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "reviewer"],
                name="uq_review_session_reviewer",
            ),
            models.CheckConstraint(
                condition=~models.Q(reviewer=models.F("reviewee")),
                name="chk_review_no_self_review",
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=5),
                name="chk_review_rating_bounds",
            ),
        ]
        indexes = [
            models.Index(fields=["reviewee", "-created_at"], name="idx_reviews_reviewee_created"),
        ]

    def __str__(self) -> str:
        return f"Review {self.rating}/5 by {self.reviewer_id} for {self.reviewee_id}"
