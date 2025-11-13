from __future__ import annotations

from typing import Any

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth import get_user_model

from groups.models import GroupMembership
from .models import Message, MessageRecipient

User = get_user_model()


class ChatConsumer(AsyncJsonWebsocketConsumer):
    """Handles group and direct chat messaging via WebSockets."""

    async def connect(self):
        user = self.scope['user']
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return

        self.chat_type = self.scope['url_route']['kwargs'].get('chat_type')
        self.chat_id = self.scope['url_route']['kwargs'].get('identifier')

        is_allowed = await self._authorize(user)
        if not is_allowed:
            await self.close(code=4003)
            return

        self.room_group_name = f"chat:{self.chat_type}:{self.chat_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code: int):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive_json(self, content: dict[str, Any], **kwargs):
        user = self.scope['user']
        message_text = content.get('message')
        if not message_text:
            return

        message = await self._persist_message(user, message_text)
        serialized = await self._serialize_message(message.id)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat.message',
                'message': serialized,
            },
        )

    async def chat_message(self, event: dict[str, Any]):
        await self.send_json(event['message'])

    @database_sync_to_async
    def _authorize(self, user: User) -> bool:
        if self.chat_type == 'group':
            return GroupMembership.objects.filter(
                group_id=self.chat_id,
                user=user,
                status=GroupMembership.Status.ACTIVE,
            ).exists()
        if self.chat_type == 'direct':
            try:
                other_user = User.objects.get(id=self.chat_id)
            except User.DoesNotExist:
                return False
            return other_user.is_active
        return False

    @database_sync_to_async
    def _persist_message(self, user: User, content: str) -> Message:
        if self.chat_type == 'group':
            message = Message.objects.create(sender=user, group_id=self.chat_id, content=content)
            recipients = GroupMembership.objects.filter(
                group_id=self.chat_id,
                status=GroupMembership.Status.ACTIVE,
            ).exclude(user=user)
            for member in recipients:
                MessageRecipient.objects.create(message=message, recipient=member.user)
            return message
        if self.chat_type == 'direct':
            message = Message.objects.create(sender=user, direct_recipient_id=self.chat_id, content=content)
            MessageRecipient.objects.create(message=message, recipient_id=self.chat_id)
            return message
        raise ValueError('Unsupported chat type')

    @database_sync_to_async
    def _serialize_message(self, message_id: str) -> dict[str, Any]:
        message = Message.objects.select_related('sender', 'group', 'direct_recipient').get(id=message_id)
        return {
            'id': str(message.id),
            'sender': str(message.sender.display_name),
            'sender_id': str(message.sender_id),
            'group': str(message.group_id) if message.group_id else None,
            'direct_recipient': str(message.direct_recipient_id) if message.direct_recipient_id else None,
            'content': message.content,
            'message_type': message.message_type,
            'created_at': message.created_at.isoformat(),
        }

