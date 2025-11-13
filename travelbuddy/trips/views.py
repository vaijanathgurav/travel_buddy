from __future__ import annotations

from django.db.models import Q
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from .models import Trip, TripRequest
from .serializers import TripRequestSerializer, TripSerializer


class TripViewSet(viewsets.ModelViewSet):
    serializer_class = TripSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ('destination', 'status', 'is_public')
    search_fields = ('title', 'destination', 'description')
    ordering_fields = ('start_date', 'created_at')

    def get_queryset(self):
        queryset = Trip.objects.select_related('owner').prefetch_related('interest_tags')
        destination = self.request.query_params.get('destination')
        interests = self.request.query_params.getlist('interest')
        budget_min = self.request.query_params.get('budget_min')
        budget_max = self.request.query_params.get('budget_max')

        if destination:
            queryset = queryset.filter(destination__icontains=destination)
        if interests:
            queryset = queryset.filter(interest_tags__tag__in=interests).distinct()
        if budget_min:
            queryset = queryset.filter(Q(budget_min__gte=budget_min) | Q(budget_max__gte=budget_min))
        if budget_max:
            queryset = queryset.filter(Q(budget_max__lte=budget_max) | Q(budget_min__lte=budget_max))
        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def publish(self, request, pk=None):
        trip = self.get_object()
        if trip.owner != request.user:
            return Response({'detail': 'Not allowed'}, status=403)
        trip.status = Trip.Status.OPEN
        trip.save(update_fields=['status'])
        return Response({'detail': 'Trip published'})

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def match(self, request):
        """Get trips with compatibility scores for the authenticated user."""
        from .utils import calculate_compatibility_score
        
        queryset = self.get_queryset().filter(status=Trip.Status.OPEN, is_public=True)
        trips_with_scores = []
        
        for trip in queryset:
            score = calculate_compatibility_score(trip, request.user)
            trip_data = self.get_serializer(trip, context={'request': request}).data
            trip_data['compatibility_score'] = score
            trips_with_scores.append(trip_data)
        
        # Sort by compatibility score (descending)
        trips_with_scores.sort(key=lambda x: x['compatibility_score'], reverse=True)
        return Response(trips_with_scores)


class TripRequestViewSet(viewsets.ModelViewSet):
    serializer_class = TripRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return TripRequest.objects.filter(
            Q(traveler=user) | Q(trip__owner=user)
        ).select_related('trip', 'traveler')

    def perform_create(self, serializer):
        serializer.save(traveler=self.request.user)

    def perform_update(self, serializer):
        trip_request: TripRequest = serializer.instance
        user = self.request.user
        if user != trip_request.trip.owner and user != trip_request.traveler:
            raise PermissionDenied('You cannot modify this request.')
        serializer.save()

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        trip_request = self.get_object()
        if trip_request.trip.owner != request.user:
            raise PermissionDenied('Only the trip owner can approve requests.')
        trip_request.status = TripRequest.Status.APPROVED
        trip_request.responded_at = timezone.now()
        trip_request.save(update_fields=['status', 'responded_at', 'updated_at'])
        self._ensure_group_membership(trip_request)
        serializer = self.get_serializer(trip_request)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def decline(self, request, pk=None):
        trip_request = self.get_object()
        if trip_request.trip.owner != request.user:
            raise PermissionDenied('Only the trip owner can decline requests.')
        trip_request.status = TripRequest.Status.DECLINED
        trip_request.responded_at = timezone.now()
        trip_request.save(update_fields=['status', 'responded_at', 'updated_at'])
        serializer = self.get_serializer(trip_request)
        return Response(serializer.data)

    def _ensure_group_membership(self, trip_request: TripRequest) -> None:
        # Automatically attach approved travelers to the first associated group (if exists and open).
        from groups.models import GroupMembership, TravelGroup
        group = trip_request.trip.groups.filter(join_policy__in=[
            TravelGroup.JoinPolicy.OPEN,
            TravelGroup.JoinPolicy.APPROVAL,
        ]).first()
        if not group:
            return
        GroupMembership.objects.get_or_create(
            group=group,
            user=trip_request.traveler,
            defaults={
                'status': GroupMembership.Status.ACTIVE,
                'role': GroupMembership.Role.MEMBER,
                'joined_at': timezone.now(),
            },
        )
