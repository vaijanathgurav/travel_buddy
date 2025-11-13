from django.contrib import admin

from .models import Message, MessageRecipient


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'group', 'direct_recipient', 'message_type', 'created_at', 'is_deleted')
    list_filter = ('message_type', 'is_deleted', 'created_at')
    search_fields = ('content', 'sender__email', 'group__name')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'


@admin.register(MessageRecipient)
class MessageRecipientAdmin(admin.ModelAdmin):
    list_display = ('message', 'recipient', 'is_read', 'read_at', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('message__content', 'recipient__email')
    readonly_fields = ('created_at', 'updated_at', 'read_at')
