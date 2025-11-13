from __future__ import annotations

from rest_framework import serializers

from groups.models import GroupMembership
from .models import Message, MessageRecipient


class MessageRecipientSerializer(serializers.ModelSerializer):
    recipient_name = serializers.CharField(source='recipient.display_name', read_only=True)

    class Meta:
        model = MessageRecipient
        fields = ('id', 'recipient', 'recipient_name', 'is_read', 'read_at', 'created_at')
        read_only_fields = ('id', 'recipient_name', 'is_read', 'read_at', 'created_at')


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.display_name', read_only=True)
    recipients = MessageRecipientSerializer(many=True, read_only=True)

    class Meta:
        model = Message
        fields = (
            'id',
            'sender',
            'sender_name',
            'group',
            'direct_recipient',
            'content',
            'message_type',
            'is_deleted',
            'created_at',
            'updated_at',
            'recipients',
        )
        read_only_fields = ('id', 'sender', 'sender_name', 'is_deleted', 'created_at', 'updated_at', 'recipients')

    def validate(self, attrs):
        group = attrs.get('group', getattr(self.instance, 'group', None))
        direct_recipient = attrs.get('direct_recipient', getattr(self.instance, 'direct_recipient', None))
        if bool(group) == bool(direct_recipient):
            raise serializers.ValidationError('Provide either a group or a direct_recipient, not both.')

        request = self.context.get('request')
        user = request.user if request else None
        if not user or not user.is_authenticated:
            raise serializers.ValidationError('Authentication required.')

        if group:
            if not GroupMembership.objects.filter(
                group=group,
                user=user,
                status=GroupMembership.Status.ACTIVE,
            ).exists():
                raise serializers.ValidationError('You are not a member of this group.')
        if direct_recipient and direct_recipient == user:
            raise serializers.ValidationError('Cannot send a direct message to yourself.')
        return attrs


class MessageCreateSerializer(MessageSerializer):
    """Serializer used for creating messages, reuses validation but hides sender field."""

    class Meta(MessageSerializer.Meta):
        read_only_fields = MessageSerializer.Meta.read_only_fields
        extra_kwargs = {
            'group': {'required': False, 'allow_null': True},
            'direct_recipient': {'required': False, 'allow_null': True},
        }

