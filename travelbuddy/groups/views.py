from __future__ import annotations

from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import GroupMembership, TravelGroup
from .serializers import GroupMembershipSerializer, TravelGroupSerializer


class TravelGroupViewSet(viewsets.ModelViewSet):
    """CRUD operations for travel groups with join/leave helpers."""

    serializer_class = TravelGroupSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ('visibility', 'join_policy')
    search_fields = ('name', 'description')
    ordering_fields = ('created_at', 'name')

    def get_queryset(self):
        queryset = (
            TravelGroup.objects.select_related('owner', 'trip')
            .prefetch_related('memberships__user')
            .all()
        )

        if not self.request.user.is_authenticated:
            return queryset.filter(visibility=TravelGroup.Visibility.PUBLIC)

        mine = self.request.query_params.get('mine') == 'true'
        if mine:
            user = self.request.user
            queryset = queryset.filter(
                Q(owner=user) | Q(memberships__user=user, memberships__status=GroupMembership.Status.ACTIVE)
            ).distinct()

        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def join(self, request, pk=None):
        group = self.get_object()
        if group.member_count >= group.max_members:
            return Response({'detail': 'Group is already full.'}, status=status.HTTP_400_BAD_REQUEST)
        membership, created = GroupMembership.objects.get_or_create(
            group=group,
            user=request.user,
            defaults={
                'role': GroupMembership.Role.MEMBER,
                'status': GroupMembership.Status.ACTIVE
                if group.join_policy == TravelGroup.JoinPolicy.OPEN
                else GroupMembership.Status.PENDING,
            },
        )
        if not created:
            return Response(
                {'detail': 'You have already requested to join this group.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if membership.status == GroupMembership.Status.ACTIVE:
            membership.joined_at = timezone.now()
            membership.save(update_fields=['joined_at'])
            message = 'Successfully joined the group.'
        else:
            message = 'Join request submitted and pending approval.'
        serializer = GroupMembershipSerializer(membership, context={'request': request})
        return Response({'detail': message, 'membership': serializer.data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def leave(self, request, pk=None):
        group = self.get_object()
        try:
            membership = GroupMembership.objects.get(group=group, user=request.user)
        except GroupMembership.DoesNotExist:
            return Response({'detail': 'Membership not found.'}, status=status.HTTP_404_NOT_FOUND)

        if membership.role == GroupMembership.Role.OWNER:
            return Response({'detail': 'Group owners cannot leave their own group.'}, status=status.HTTP_400_BAD_REQUEST)

        membership.status = GroupMembership.Status.LEFT
        membership.save(update_fields=['status', 'updated_at'])
        return Response({'detail': 'You have left the group.'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def approve_member(self, request, pk=None):
        group = self.get_object()
        membership_id = request.data.get('membership_id')
        if not membership_id:
            return Response({'detail': 'membership_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if group.owner != request.user:
            return Response({'detail': 'Only the group owner can approve members.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            membership = GroupMembership.objects.get(id=membership_id, group=group)
        except GroupMembership.DoesNotExist:
            return Response({'detail': 'Membership not found.'}, status=status.HTTP_404_NOT_FOUND)

        membership.status = GroupMembership.Status.ACTIVE
        membership.joined_at = membership.joined_at or timezone.now()
        membership.save(update_fields=['status', 'joined_at', 'updated_at'])
        serializer = GroupMembershipSerializer(membership, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reject_member(self, request, pk=None):
        group = self.get_object()
        membership_id = request.data.get('membership_id')
        if not membership_id:
            return Response({'detail': 'membership_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if group.owner != request.user:
            return Response({'detail': 'Only the group owner can reject members.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            membership = GroupMembership.objects.get(id=membership_id, group=group)
        except GroupMembership.DoesNotExist:
            return Response({'detail': 'Membership not found.'}, status=status.HTTP_404_NOT_FOUND)

        membership.status = GroupMembership.Status.BLOCKED
        membership.save(update_fields=['status', 'updated_at'])
        return Response({'detail': 'Membership request rejected.'})


class GroupMembershipViewSet(viewsets.ModelViewSet):
    """Viewset for managing memberships within groups."""

    serializer_class = GroupMembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return GroupMembership.objects.select_related('group', 'user', 'group__owner').filter(
            Q(user=user) | Q(group__owner=user)
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        membership: GroupMembership = serializer.instance
        if membership.group.owner != self.request.user and membership.user != self.request.user:
            raise PermissionDenied('You cannot modify this membership.')
        serializer.save()
