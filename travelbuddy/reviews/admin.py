from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reviewer', 'reviewee', 'rating', 'trip', 'group', 'is_flagged', 'created_at')
    list_filter = ('rating', 'is_anonymous', 'is_flagged', 'created_at')
    search_fields = ('feedback', 'reviewer__email', 'reviewee__email')
    readonly_fields = ('created_at', 'updated_at')
