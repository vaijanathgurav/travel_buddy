from __future__ import annotations

from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from groups.models import GroupMembership
from .models import Message, MessageRecipient
from .serializers import MessageCreateSerializer, MessageSerializer


class MessageViewSet(viewsets.ModelViewSet):
    """Expose chat messages for groups and direct messaging."""

    queryset = Message.objects.select_related('sender', 'group', 'direct_recipient')
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return MessageCreateSerializer
        return MessageSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()

        group_id = self.request.query_params.get('group')
        direct_user_id = self.request.query_params.get('direct_user')

        if group_id:
            queryset = queryset.filter(group_id=group_id, group__memberships__user=user).distinct()
        elif direct_user_id:
            queryset = queryset.filter(
                Q(sender=user, direct_recipient_id=direct_user_id)
                | Q(sender_id=direct_user_id, direct_recipient=user)
            )
        else:
            queryset = queryset.filter(
                Q(group__memberships__user=user) | Q(direct_recipient=user) | Q(sender=user)
            ).distinct()
        return queryset.order_by('-created_at')

    def perform_create(self, serializer):
        message = serializer.save(sender=self.request.user)
        self._create_recipients(message)

    def perform_update(self, serializer):
        message: Message = serializer.instance
        if message.sender != self.request.user:
            raise PermissionDenied('You can only update your own messages.')
        serializer.save()

    def _create_recipients(self, message: Message) -> None:
        recipients = []
        if message.group:
            active_members = GroupMembership.objects.filter(
                group=message.group, status=GroupMembership.Status.ACTIVE
            ).exclude(user=message.sender)
            recipients = [member.user for member in active_members]
        elif message.direct_recipient:
            recipients = [message.direct_recipient]

        for user in recipients:
            MessageRecipient.objects.create(message=message, recipient=user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        message = self.get_object()
        recipient_record = MessageRecipient.objects.filter(message=message, recipient=request.user).first()
        if not recipient_record:
            return Response({'detail': 'No receipt found.'}, status=status.HTTP_404_NOT_FOUND)
        if not recipient_record.is_read:
            recipient_record.is_read = True
            recipient_record.read_at = timezone.now()
            recipient_record.save(update_fields=['is_read', 'read_at', 'updated_at'])
        serializer = MessageSerializer(message, context={'request': request})
        return Response(serializer.data)
