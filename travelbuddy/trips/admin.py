from django.contrib import admin

from .models import Trip, TripInterest, TripRequest


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('title', 'destination', 'owner', 'start_date', 'end_date', 'status', 'max_travelers', 'created_at')
    list_filter = ('status', 'is_public', 'start_date', 'created_at')
    search_fields = ('title', 'destination', 'description', 'owner__email')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'start_date'


@admin.register(TripInterest)
class TripInterestAdmin(admin.ModelAdmin):
    list_display = ('trip', 'tag', 'created_at')
    list_filter = ('tag', 'created_at')
    search_fields = ('trip__title', 'tag')


@admin.register(TripRequest)
class TripRequestAdmin(admin.ModelAdmin):
    list_display = ('trip', 'traveler', 'status', 'created_at', 'responded_at')
    list_filter = ('status', 'created_at')
    search_fields = ('trip__title', 'traveler__email', 'message')
    readonly_fields = ('created_at', 'updated_at', 'responded_at')
