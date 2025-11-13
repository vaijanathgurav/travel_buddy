from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class TravelGroup(UUIDModel, TimeStampedModel):
    """Represents a travel group around a specific trip or interest."""

    class Visibility(models.TextChoices):
        PUBLIC = 'public', _('Public')
        PRIVATE = 'private', _('Private')

    class JoinPolicy(models.TextChoices):
        OPEN = 'open', _('Open')
        APPROVAL = 'approval', _('Requires Approval')
        INVITE_ONLY = 'invite_only', _('Invite Only')

    trip = models.ForeignKey(
        'trips.Trip', related_name='groups', on_delete=models.SET_NULL, null=True, blank=True
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='owned_groups', on_delete=models.CASCADE
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    visibility = models.CharField(
        max_length=20, choices=Visibility.choices, default=Visibility.PUBLIC
    )
    join_policy = models.CharField(
        max_length=20, choices=JoinPolicy.choices, default=JoinPolicy.APPROVAL
    )
    max_members = models.PositiveIntegerField(default=10)

    class Meta:
        verbose_name = _('travel group')
        verbose_name_plural = _('travel groups')
        ordering = ['name']

    def __str__(self) -> str:
        return self.name

    @property
    def member_count(self) -> int:
        return self.memberships.filter(status=GroupMembership.Status.ACTIVE).count()


class GroupMembership(UUIDModel, TimeStampedModel):
    """Represents a user's membership within a travel group."""

    class Role(models.TextChoices):
        MEMBER = 'member', _('Member')
        MODERATOR = 'moderator', _('Moderator')
        OWNER = 'owner', _('Owner')

    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        ACTIVE = 'active', _('Active')
        BLOCKED = 'blocked', _('Blocked')
        LEFT = 'left', _('Left')

    group = models.ForeignKey(
        TravelGroup, related_name='memberships', on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name='group_memberships', on_delete=models.CASCADE
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    joined_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('group', 'user')
        indexes = [
            models.Index(fields=['group', 'status']),
            models.Index(fields=['user', 'status']),
        ]

    def __str__(self) -> str:
        return f"{self.user} in {self.group}"

    def activate(self):
        self.status = self.Status.ACTIVE
        if not self.joined_at:
            from django.utils import timezone

            self.joined_at = timezone.now()
        self.save(update_fields=['status', 'joined_at', 'updated_at'])
