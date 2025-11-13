from django.contrib import admin

from .models import AdminLog


@admin.register(AdminLog)
class AdminLogAdmin(admin.ModelAdmin):
    list_display = ('admin', 'action', 'severity', 'target_user', 'target_trip', 'created_at')
    list_filter = ('severity', 'action', 'created_at')
    search_fields = ('action', 'notes', 'admin__email', 'target_user__email')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'
