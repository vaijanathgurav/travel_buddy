from __future__ import annotations

from rest_framework import serializers

from .models import GroupMembership, TravelGroup


class GroupMembershipSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.display_name', read_only=True)

    class Meta:
        model = GroupMembership
        fields = (
            'id',
            'group',
            'user',
            'user_name',
            'role',
            'status',
            'joined_at',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'joined_at', 'created_at', 'updated_at', 'user', 'status')


class TravelGroupSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.display_name', read_only=True)
    member_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = TravelGroup
        fields = (
            'id',
            'trip',
            'owner',
            'owner_name',
            'name',
            'description',
            'visibility',
            'join_policy',
            'max_members',
            'member_count',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'owner', 'member_count', 'created_at', 'updated_at')

