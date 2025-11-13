from __future__ import annotations

from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source='reviewer.display_name', read_only=True)
    reviewee_name = serializers.CharField(source='reviewee.display_name', read_only=True)

    class Meta:
        model = Review
        fields = (
            'id',
            'reviewer',
            'reviewer_name',
            'reviewee',
            'reviewee_name',
            'trip',
            'group',
            'rating',
            'feedback',
            'is_anonymous',
            'is_flagged',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'id',
            'reviewer',
            'reviewer_name',
            'is_flagged',
            'created_at',
            'updated_at',
        )

    def validate(self, attrs):
        reviewer = self.context['request'].user if 'request' in self.context else None
        reviewee = attrs.get('reviewee') or getattr(self.instance, 'reviewee', None)
        if reviewer and reviewee and reviewer == reviewee:
            raise serializers.ValidationError('You cannot review yourself.')
        return attrs

