from django.db import transaction

from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes,
)
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token

from .models import Profile, NotificationPreference

from .serializers import (
    RegistrationSerializer,
    ProfileSerializer,
    ChangePasswordSerializer,
    NotificationPreferenceSerializer,
)


@api_view(["GET", "PUT", "PATCH"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def user_profile(request):

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == "GET":
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)

    serializer = ProfileSerializer(
        profile,
        data=request.data,
        partial=(request.method == "PATCH")
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(["POST"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def change_password(request):

    serializer = ChangePasswordSerializer(
        data=request.data,
        context={"request": request}
    )

    serializer.is_valid(raise_exception=True)

    old_password = serializer.validated_data["old_password"]
    new_password = serializer.validated_data["new_password"]

    if not request.user.check_password(old_password):
        return Response(
            {
                "old_password": [
                    "Current password is incorrect."
                ]
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic():

        request.user.set_password(new_password)

        request.user.save(
            update_fields=["password"]
        )

        # Delete the existing authentication token.
        request.auth.delete()

        # Generate a new authentication token.
        new_token = Token.objects.create(
            user=request.user
        )

    return Response(
        {
            "message": "Password changed successfully.",
            "token": new_token.key
        },
        status=status.HTTP_200_OK
    )

@api_view(["POST"])
@permission_classes([AllowAny])
def register_user(request):

    serializer = RegistrationSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    with transaction.atomic():

        user = serializer.save()

        token = Token.objects.create(
            user=user
        )

    return Response(
        {
            "message": "Account created successfully.",
            "token": token.key,
            "username": user.username,
            "email": user.email,
        },
        status=status.HTTP_201_CREATED
    )

@api_view(["GET", "PATCH"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def notification_preferences(request):

    preferences, _ = (
        NotificationPreference.objects.get_or_create(
            user=request.user
        )
    )

    if request.method == "GET":
        serializer = NotificationPreferenceSerializer(
            preferences
        )

        return Response(serializer.data)

    serializer = NotificationPreferenceSerializer(
        preferences,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )