from __future__ import annotations

import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from travelbuddy.model_mixins import TimeStampedModel, UUIDModel


class UserManager(BaseUserManager):
    """Custom manager using email as the unique identifier."""

    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields):
        if not email:
            raise ValueError('The email address must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        extra_fields.setdefault('role', User.Role.TRAVELER)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', User.Role.ADMIN)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(email, password, **extra_fields)


class User(AbstractUser, TimeStampedModel):
    """Application user with extended profile data."""

    class Gender(models.TextChoices):
        MALE = 'male', _('Male')
        FEMALE = 'female', _('Female')
        NON_BINARY = 'non_binary', _('Non-binary')
        OTHER = 'other', _('Other')
        UNSPECIFIED = 'unspecified', _('Prefer not to say')

    class Role(models.TextChoices):
        TRAVELER = 'traveler', _('Traveler')
        ADMIN = 'admin', _('Admin')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None  # remove username field
    email = models.EmailField(_('email address'), unique=True)

    first_name = models.CharField(_('first name'), max_length=150, blank=True)
    last_name = models.CharField(_('last name'), max_length=150, blank=True)
    gender = models.CharField(_('gender'), max_length=20, choices=Gender.choices, default=Gender.UNSPECIFIED)
    date_of_birth = models.DateField(_('date of birth'), null=True, blank=True)
    bio = models.TextField(_('bio'), blank=True)
    home_location = models.CharField(_('home location'), max_length=255, blank=True)
    preferred_travel_styles = models.JSONField(_('preferred travel styles'), default=list, blank=True)
    interests = models.JSONField(_('interests'), default=list, blank=True)
    travel_budget_min = models.DecimalField(
        _('minimum budget'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
    )
    travel_budget_max = models.DecimalField(
        _('maximum budget'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
    )
    is_verified = models.BooleanField(_('is verified'), default=False)
    verification_level = models.PositiveSmallIntegerField(_('verification level'), default=0)
    role = models.CharField(_('role'), max_length=20, choices=Role.choices, default=Role.TRAVELER)
    average_rating = models.DecimalField(
        _('average rating'),
        max_digits=3,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        default=0,
    )
    rating_count = models.PositiveIntegerField(_('rating count'), default=0)
    profile_complete = models.BooleanField(_('profile complete'), default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    def __str__(self) -> str:
        return self.email

    @property
    def display_name(self) -> str:
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.email.split('@')[0]

    def increment_rating(self, value: float) -> None:
        total = (self.average_rating or 0) * self.rating_count
        total += value
        self.rating_count += 1
        self.average_rating = total / self.rating_count if self.rating_count else 0
        self.save(update_fields=['average_rating', 'rating_count'])


class OTPToken(UUIDModel, TimeStampedModel):
    """Temporary verification token for email/OTP flows."""

    class Channel(models.TextChoices):
        EMAIL = 'email', _('Email')
        SMS = 'sms', _('SMS')
    user = models.ForeignKey(User, related_name='otp_tokens', on_delete=models.CASCADE)
    channel = models.CharField(max_length=20, choices=Channel.choices, default=Channel.EMAIL)
    token = models.CharField(max_length=10)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=['token', 'channel']),
            models.Index(fields=['expires_at']),
        ]
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"{self.channel} token for {self.user.email}"
