from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Trip


class TripModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='traveler@example.com',
            password='strongpassword123',
        )

    def test_trip_duration_computed_correctly(self):
        trip = Trip.objects.create(
            owner=self.user,
            title='Weekend in Paris',
            destination='Paris',
            start_date=date(2025, 5, 2),
            end_date=date(2025, 5, 5),
            status=Trip.Status.OPEN,
        )
        self.assertEqual(trip.duration_days, 4)

    def test_trip_validation_rejects_invalid_dates(self):
        trip = Trip(
            owner=self.user,
            title='Invalid Trip',
            destination='Berlin',
            start_date=date(2025, 6, 10),
            end_date=date(2025, 6, 8),
        )
        with self.assertRaises(ValidationError):
            trip.clean()
