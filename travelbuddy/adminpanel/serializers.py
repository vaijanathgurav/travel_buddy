from __future__ import annotations

from rest_framework import serializers

from .models import AdminLog


class AdminLogSerializer(serializers.ModelSerializer):
    admin_name = serializers.CharField(source='admin.display_name', read_only=True)

    class Meta:
        model = AdminLog
        fields = (
            'id',
            'admin',
            'admin_name',
            'action',
            'severity',
            'target_user',
            'target_trip',
            'target_group',
            'notes',
            'metadata',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'admin', 'admin_name', 'created_at', 'updated_at')

