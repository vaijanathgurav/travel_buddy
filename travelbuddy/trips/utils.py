"""
Utility functions for trip matching and compatibility scoring.
"""
from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Trip
    from accounts.models import User


def calculate_compatibility_score(trip: Trip, user: User) -> float:
    """
    Calculate a compatibility score (0-100) between a trip and a user.
    
    Factors considered:
    - Budget overlap (40%)
    - Interest overlap (30%)
    - Date availability (20%)
    - User verification status (10%)
    """
    score = 0.0
    
    # Budget compatibility (40%)
    budget_score = _calculate_budget_compatibility(trip, user)
    score += budget_score * 0.4
    
    # Interest overlap (30%)
    interest_score = _calculate_interest_overlap(trip, user)
    score += interest_score * 0.3
    
    # Date availability (20%) - simplified, assumes user is available
    # In a real system, you'd check user's calendar
    date_score = 80.0  # Default assumption
    score += date_score * 0.2
    
    # Verification bonus (10%)
    verification_score = 100.0 if user.is_verified else 50.0
    score += verification_score * 0.1
    
    return round(score, 2)


def _calculate_budget_compatibility(trip: Trip, user: User) -> float:
    """Calculate budget overlap percentage."""
    if not trip.budget_min or not trip.budget_max:
        return 50.0  # Neutral if trip budget not specified
    
    if not user.travel_budget_min or not user.travel_budget_max:
        return 50.0  # Neutral if user budget not specified
    
    trip_min = float(trip.budget_min)
    trip_max = float(trip.budget_max)
    user_min = float(user.travel_budget_min)
    user_max = float(user.travel_budget_max)
    
    # Calculate overlap
    overlap_min = max(trip_min, user_min)
    overlap_max = min(trip_max, user_max)
    
    if overlap_min > overlap_max:
        return 0.0  # No overlap
    
    # Calculate overlap percentage
    trip_range = trip_max - trip_min
    overlap_range = overlap_max - overlap_min
    
    if trip_range == 0:
        return 100.0 if trip_min >= user_min and trip_min <= user_max else 0.0
    
    overlap_percentage = (overlap_range / trip_range) * 100
    return min(overlap_percentage, 100.0)


def _calculate_interest_overlap(trip: Trip, user: User) -> float:
    """Calculate interest overlap percentage."""
    trip_interests = set(tag.tag.lower() for tag in trip.interest_tags.all())
    user_interests = set(interest.lower() for interest in (user.interests or []))
    
    if not trip_interests and not user_interests:
        return 50.0  # Neutral if neither has interests
    
    if not trip_interests or not user_interests:
        return 25.0  # Low score if only one has interests
    
    # Calculate Jaccard similarity
    intersection = trip_interests & user_interests
    union = trip_interests | user_interests
    
    if not union:
        return 0.0
    
    similarity = len(intersection) / len(union)
    return similarity * 100.0

