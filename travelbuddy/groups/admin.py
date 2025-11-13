from django.contrib import admin

from .models import GroupMembership, TravelGroup


@admin.register(TravelGroup)
class TravelGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'trip', 'visibility', 'join_policy', 'member_count', 'max_members', 'created_at')
    list_filter = ('visibility', 'join_policy', 'created_at')
    search_fields = ('name', 'description', 'owner__email')
    readonly_fields = ('created_at', 'updated_at', 'member_count')


@admin.register(GroupMembership)
class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = ('group', 'user', 'role', 'status', 'joined_at', 'created_at')
    list_filter = ('role', 'status', 'created_at')
    search_fields = ('group__name', 'user__email')
    readonly_fields = ('created_at', 'updated_at', 'joined_at')
