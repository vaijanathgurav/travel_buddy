from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'channel', 'is_read', 'created_at', 'sent_at')
    list_filter = ('notification_type', 'channel', 'is_read', 'created_at')
    search_fields = ('user__email', 'notification_type')
    readonly_fields = ('created_at', 'updated_at', 'read_at', 'sent_at')
    date_hierarchy = 'created_at'
