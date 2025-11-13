from __future__ import annotations

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import OTPToken, User
from .serializers import OTPVerifySerializer, RegisterSerializer, UserSerializer


class RegisterView(generics.CreateAPIView):
    """Handles traveler registration."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class VerifyOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = OTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({'detail': 'Account verified successfully', 'user_id': str(user.id)})


class ResendOTPView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        email = request.data.get('email')
        if not email:
            return Response({'detail': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        if user.is_verified:
            return Response({'detail': 'User is already verified'}, status=status.HTTP_400_BAD_REQUEST)
        # invalidate old tokens
        OTPToken.objects.filter(user=user, is_used=False).update(is_used=True)
        RegisterSerializer()._create_otp(user)  # reuse method to send OTP
        return Response({'detail': 'Verification code resent'})


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
