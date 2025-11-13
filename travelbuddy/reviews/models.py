from __future__ import annotations

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class Review(UUIDModel, TimeStampedModel):
    """Peer review between travel buddies."""

    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='given_reviews', on_delete=models.CASCADE
    )
    reviewee = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='received_reviews', on_delete=models.CASCADE
    )
    trip = models.ForeignKey(
        'trips.Trip', related_name='reviews', on_delete=models.SET_NULL, null=True, blank=True
    )
    group = models.ForeignKey(
        'groups.TravelGroup', related_name='reviews', on_delete=models.SET_NULL, null=True, blank=True
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    feedback = models.TextField(blank=True)
    is_anonymous = models.BooleanField(default=False)
    is_flagged = models.BooleanField(default=False)

    class Meta:
        unique_together = ('reviewer', 'reviewee', 'trip')
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"Review {self.rating} from {self.reviewer} to {self.reviewee}"
