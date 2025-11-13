from __future__ import annotations

from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            'id',
            'user',
            'notification_type',
            'channel',
            'source_id',
            'payload',
            'is_read',
            'read_at',
            'sent_at',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'user', 'sent_at', 'created_at', 'updated_at')

