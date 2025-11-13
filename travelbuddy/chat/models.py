from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class Message(UUIDModel, TimeStampedModel):
    """Message entity for group or direct chats."""

    class MessageType(models.TextChoices):
        TEXT = 'text', _('Text')
        SYSTEM = 'system', _('System')
        MEDIA = 'media', _('Media')

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='sent_messages', on_delete=models.CASCADE
    )
    group = models.ForeignKey(
        'groups.TravelGroup',
        related_name='messages',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    direct_recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='direct_messages',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    content = models.TextField()
    message_type = models.CharField(max_length=20, choices=MessageType.choices, default=MessageType.TEXT)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['group', 'created_at']),
            models.Index(fields=['direct_recipient', 'created_at']),
        ]

    def __str__(self) -> str:
        if self.group:
            return f"[{self.group}] {self.sender}: {self.content[:50]}"
        return f"{self.sender} -> {self.direct_recipient}: {self.content[:50]}"


class MessageRecipient(UUIDModel, TimeStampedModel):
    """Read receipt tracking for messages."""

    message = models.ForeignKey(Message, related_name='recipients', on_delete=models.CASCADE)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='message_receipts', on_delete=models.CASCADE
    )
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('message', 'recipient')
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
        ]

    def __str__(self) -> str:
        return f"{self.recipient} read {self.message_id}"
