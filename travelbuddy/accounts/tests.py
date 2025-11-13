from datetime import timedelta

from django.core import mail
from django.test import TestCase
from django.utils import timezone

from .models import OTPToken, User
from .serializers import OTPVerifySerializer, RegisterSerializer


class UserManagerTests(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(email='user@example.com', password='safe-password')
        self.assertEqual(user.email, 'user@example.com')
        self.assertTrue(user.check_password('safe-password'))
        self.assertFalse(user.is_staff)
        self.assertEqual(user.role, User.Role.TRAVELER)


class RegistrationSerializerTests(TestCase):
    def test_register_serializer_creates_user_and_sends_otp(self):
        serializer = RegisterSerializer(
            data={
                'email': 'newuser@example.com',
                'password': 'strong-password',
                'first_name': 'New',
                'last_name': 'User',
            }
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())
        self.assertEqual(user.first_name, 'New')
        self.assertEqual(len(mail.outbox), 1)
        otp = OTPToken.objects.filter(user=user).latest('created_at')
        self.assertGreater(otp.expires_at, timezone.now())


class OTPVerifySerializerTests(TestCase):
    def test_verify_token_marks_user_verified(self):
        user = User.objects.create_user(email='verify@example.com', password='password')
        otp = OTPToken.objects.create(
            user=user,
            token='123456',
            expires_at=timezone.now() + timedelta(minutes=10),
        )
        serializer = OTPVerifySerializer(
            data={
                'email': user.email,
                'token': otp.token,
            }
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)
        verified_user = serializer.save()
        otp.refresh_from_db()
        self.assertTrue(verified_user.is_verified)
        self.assertTrue(otp.is_used)
