from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class Notification(UUIDModel, TimeStampedModel):
    """Notification entry for in-app alerts or email queue."""

    class Channel(models.TextChoices):
        IN_APP = 'in_app', _('In App')
        EMAIL = 'email', _('Email')
        PUSH = 'push', _('Push')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='notifications', on_delete=models.CASCADE
    )
    notification_type = models.CharField(max_length=50)
    channel = models.CharField(max_length=20, choices=Channel.choices, default=Channel.IN_APP)
    source_id = models.UUIDField(null=True, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['notification_type']),
        ]
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.notification_type} for {self.user}"
