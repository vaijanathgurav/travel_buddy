from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import OTPToken, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'role', 'is_verified', 'average_rating', 'created_at')
    list_filter = ('role', 'is_verified', 'is_staff', 'is_superuser')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-created_at',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Travel Profile', {
            'fields': (
                'gender', 'date_of_birth', 'bio', 'home_location',
                'preferred_travel_styles', 'interests',
                'travel_budget_min', 'travel_budget_max',
            )
        }),
        ('Verification', {
            'fields': ('is_verified', 'verification_level', 'role', 'average_rating', 'rating_count', 'profile_complete')
        }),
    )


@admin.register(OTPToken)
class OTPTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'channel', 'token', 'is_used', 'expires_at', 'created_at')
    list_filter = ('channel', 'is_used', 'expires_at')
    search_fields = ('user__email', 'token')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
