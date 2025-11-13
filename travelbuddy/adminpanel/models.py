from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class AdminLog(UUIDModel, TimeStampedModel):
    """Audit log for admin actions on the platform."""

    class Severity(models.TextChoices):
        INFO = 'info', _('Info')
        WARNING = 'warning', _('Warning')
        CRITICAL = 'critical', _('Critical')

    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='admin_actions', on_delete=models.CASCADE
    )
    action = models.CharField(max_length=120)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.INFO)
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='moderated_entries',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    target_trip = models.ForeignKey(
        'trips.Trip', related_name='moderation_logs', on_delete=models.SET_NULL, null=True, blank=True
    )
    target_group = models.ForeignKey(
        'groups.TravelGroup',
        related_name='moderation_logs',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    notes = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.action} by {self.admin}"
