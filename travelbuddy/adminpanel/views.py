from __future__ import annotations

from django.db.models import Count
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models import User
from trips.models import Trip
from groups.models import TravelGroup
from reviews.models import Review
from .models import AdminLog
from .serializers import AdminLogSerializer


class AdminLogViewSet(viewsets.ModelViewSet):
    """Admin-only endpoints for moderation logs and dashboards."""

    serializer_class = AdminLogSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = AdminLog.objects.select_related('admin', 'target_user', 'target_trip', 'target_group').order_by(
        '-created_at'
    )

    def perform_create(self, serializer):
        serializer.save(admin=self.request.user)

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        data = {
            'total_users': User.objects.count(),
            'verified_users': User.objects.filter(is_verified=True).count(),
            'active_trips': Trip.objects.filter(status=Trip.Status.OPEN).count(),
            'groups': TravelGroup.objects.count(),
            'reviews_pending': Review.objects.filter(is_flagged=True).count(),
        }
        return Response(data, status=status.HTTP_200_OK)
