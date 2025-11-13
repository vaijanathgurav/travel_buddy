from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class Trip(UUIDModel, TimeStampedModel):
    """Represents a planned trip created by a traveler."""

    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        OPEN = 'open', _('Open')
        FULL = 'full', _('Full')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='trips', on_delete=models.CASCADE
    )
    title = models.CharField(max_length=150)
    destination = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField()
    budget_min = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], null=True, blank=True
    )
    budget_max = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
    )
    currency = models.CharField(max_length=3, default='USD')
    interests = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    max_travelers = models.PositiveIntegerField(default=4)
    is_public = models.BooleanField(default=True)

    class Meta:
        ordering = ['start_date']
        indexes = [
            models.Index(fields=['destination', 'start_date', 'end_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self) -> str:
        return f"{self.title} - {self.destination}"

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days + 1

    def clean(self) -> None:
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError(_('End date cannot be earlier than start date.'))
        if self.budget_min and self.budget_max and self.budget_min > self.budget_max:
            raise ValidationError(_('Maximum budget must be greater than minimum budget.'))


class TripInterest(UUIDModel, TimeStampedModel):
    """Simple tag to support filtering by interests."""

    trip = models.ForeignKey(Trip, related_name='interest_tags', on_delete=models.CASCADE)
    tag = models.CharField(max_length=75)

    class Meta:
        unique_together = ('trip', 'tag')
        ordering = ['tag']

    def __str__(self) -> str:
        return f"{self.tag} ({self.trip})"


class TripRequest(UUIDModel, TimeStampedModel):
    """Request submitted by a traveler to join a trip."""

    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        DECLINED = 'declined', _('Declined')
        CANCELLED = 'cancelled', _('Cancelled')

    trip = models.ForeignKey(Trip, related_name='requests', on_delete=models.CASCADE)
    traveler = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='trip_requests', on_delete=models.CASCADE
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    message = models.TextField(blank=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('trip', 'traveler')
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.traveler} -> {self.trip} ({self.get_status_display()})"
