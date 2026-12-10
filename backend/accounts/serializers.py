from rest_framework import serializers

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction

from .models import (
    Profile,
    NotificationPreference,
)


class RegistrationSerializer(serializers.Serializer):

    username = serializers.CharField(
        max_length=150
    )

    full_name = serializers.CharField(
        max_length=150
    )

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate_username(self, value):

        value = value.strip()

        if User.objects.filter(
            username__iexact=value
        ).exists():

            raise serializers.ValidationError(
                "Username already exists."
            )

        return value

    def validate_email(self, value):

        value = value.strip().lower()

        if User.objects.filter(
            email__iexact=value
        ).exists():

            raise serializers.ValidationError(
                "Email already registered."
            )

        return value

    def validate_password(self, value):

        try:
            validate_password(value)

        except DjangoValidationError as error:
            raise serializers.ValidationError(
                error.messages
            )

        return value

    def validate(self, attrs):

        if attrs["password"] != attrs["confirm_password"]:

            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        validated_data.pop("confirm_password")

        password = validated_data.pop("password")

        username = validated_data.pop("username")

        email = validated_data.pop("email")

        full_name = validated_data.pop("full_name")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Profile.objects.create(
            user=user,
            full_name=full_name
        )

        NotificationPreference.objects.create(
            user=user
        )

        return user


class ProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = Profile

        fields = [
            "username",
            "email",
            "full_name",
            "bio",
            "location",
            "github_url",
            "linkedin_url",
        ]


class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    def validate_new_password(self, value):

        user = self.context["request"].user

        try:
            validate_password(value, user)

        except DjangoValidationError as error:
            raise serializers.ValidationError(
                error.messages
            )

        return value

    def validate(self, attrs):

        old_password = attrs["old_password"]
        new_password = attrs["new_password"]
        confirm_password = attrs["confirm_password"]

        if new_password != confirm_password:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        if old_password == new_password:
            raise serializers.ValidationError({
                "new_password": "New password must be different from the current password."
            })

        return attrs


class NotificationPreferenceSerializer(serializers.ModelSerializer):

    class Meta:
        model = NotificationPreference

        fields = [
            "email_notifications",
            "job_notifications",
            "roadmap_notifications",
            "updated_at",
        ]

        read_only_fields = [
            "updated_at"
        ]