from __future__ import annotations

from datetime import timedelta
import random

from django.conf import settings
from django.utils import timezone
from django.core.mail import send_mail

from rest_framework import serializers

from .models import OTPToken, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'first_name',
            'last_name',
            'gender',
            'date_of_birth',
            'bio',
            'home_location',
            'preferred_travel_styles',
            'interests',
            'travel_budget_min',
            'travel_budget_max',
            'is_verified',
            'verification_level',
            'role',
            'average_rating',
            'rating_count',
            'profile_complete',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'is_verified',
            'verification_level',
            'role',
            'average_rating',
            'rating_count',
            'profile_complete',
            'created_at',
            'updated_at',
        )


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('email', 'password', 'first_name', 'last_name')

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save(update_fields=['password'])
        self._create_otp(user)
        return user

    def _create_otp(self, user: User) -> OTPToken:
        token = f"{random.randint(100000, 999999)}"
        expires_at = timezone.now() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
        OTPToken.objects.create(user=user, token=token, expires_at=expires_at)
        send_mail(
            subject="Travel Buddy Verification Code",
            message=f"Your verification code is {token}. It expires in {settings.OTP_EXPIRY_MINUTES} minutes.",
            from_email=settings.EMAIL_HOST_USER or 'no-reply@travelbuddy.app',
            recipient_list=[user.email],
            fail_silently=True,
        )
        return token


class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.CharField(max_length=10)

    def validate(self, attrs):
        email = attrs['email']
        token = attrs['token']
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError({'email': 'User not found'}) from exc

        otp = (
            OTPToken.objects.filter(user=user, token=token, is_used=False)
            .order_by('-created_at')
            .first()
        )
        if not otp:
            raise serializers.ValidationError({'token': 'Invalid token'})
        if otp.expires_at < timezone.now():
            raise serializers.ValidationError({'token': 'Token has expired'})

        attrs['user'] = user
        attrs['otp'] = otp
        return attrs

    def save(self, **kwargs):
        user: User = self.validated_data['user']
        otp: OTPToken = self.validated_data['otp']
        user.is_verified = True
        user.verification_level = max(user.verification_level, 1)
        user.save(update_fields=['is_verified', 'verification_level'])
        otp.is_used = True
        otp.save(update_fields=['is_used'])
        return user

