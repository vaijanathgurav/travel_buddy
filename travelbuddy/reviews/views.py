from __future__ import annotations

from django.db.models import Avg, Count, Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from accounts.models import User
from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """Expose CRUD operations for traveler reviews."""

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = Review.objects.select_related('reviewer', 'reviewee', 'trip', 'group')
        if self.request.query_params.get('received') == 'true':
            return queryset.filter(reviewee=user)
        if self.request.query_params.get('given') == 'true':
            return queryset.filter(reviewer=user)
        return queryset.filter(Q(reviewer=user) | Q(reviewee=user))

    def perform_create(self, serializer):
        review = serializer.save(reviewer=self.request.user)
        self._update_user_rating(review.reviewee)

    def perform_update(self, serializer):
        review = serializer.instance
        if review.reviewer != self.request.user:
            raise PermissionDenied('You can only update reviews you created.')
        serializer.save()
        self._update_user_rating(review.reviewee)

    def perform_destroy(self, instance):
        reviewee = instance.reviewee
        if instance.reviewer != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied('You cannot delete this review.')
        super().perform_destroy(instance)
        self._update_user_rating(reviewee)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def flag(self, request, pk=None):
        review = self.get_object()
        review.is_flagged = True
        review.save(update_fields=['is_flagged', 'updated_at'])
        return Response({'detail': 'Review flagged for moderation.'}, status=status.HTTP_200_OK)

    def _update_user_rating(self, user: User) -> None:
        aggregates = Review.objects.filter(reviewee=user).aggregate(
            avg_rating=Avg('rating'),
            total=Count('id'),
        )
        user.average_rating = aggregates['avg_rating'] or 0
        user.rating_count = aggregates['total'] or 0
        user.save(update_fields=['average_rating', 'rating_count'])
