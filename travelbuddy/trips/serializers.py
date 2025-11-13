from __future__ import annotations

from rest_framework import serializers

from .models import Trip, TripInterest, TripRequest


class TripInterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = TripInterest
        fields = ('id', 'tag', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class TripSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.display_name', read_only=True)
    interests = serializers.ListField(child=serializers.CharField(), required=False)

    class Meta:
        model = Trip
        fields = (
            'id',
            'owner',
            'owner_name',
            'title',
            'destination',
            'start_date',
            'end_date',
            'budget_min',
            'budget_max',
            'currency',
            'interests',
            'description',
            'status',
            'max_travelers',
            'is_public',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'owner', 'status', 'created_at', 'updated_at')

    def create(self, validated_data):
        interests = validated_data.pop('interests', [])
        trip = Trip.objects.create(**validated_data)
        self._save_interests(trip, interests)
        return trip

    def update(self, instance, validated_data):
        interests = validated_data.pop('interests', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if interests is not None:
            instance.interest_tags.all().delete()
            self._save_interests(instance, interests)
        return instance

    def _save_interests(self, trip: Trip, interests: list[str]) -> None:
        for tag in interests:
            TripInterest.objects.create(trip=trip, tag=tag)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['interests'] = [tag.tag for tag in instance.interest_tags.all()]
        # Add compatibility score if user is authenticated and in context
        request = self.context.get('request')
        if request and request.user and request.user.is_authenticated:
            from .utils import calculate_compatibility_score
            data['compatibility_score'] = calculate_compatibility_score(instance, request.user)
        return data


class TripRequestSerializer(serializers.ModelSerializer):
    traveler_name = serializers.CharField(source='traveler.display_name', read_only=True)

    class Meta:
        model = TripRequest
        fields = (
            'id',
            'trip',
            'traveler',
            'traveler_name',
            'status',
            'message',
            'responded_at',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'status', 'responded_at', 'created_at', 'updated_at', 'traveler')

