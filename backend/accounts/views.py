from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import authentication_classes
from rest_framework.response import Response
from rest_framework import status

from .serializers import ProfileSerializer, ChangePasswordSerializer
from rest_framework.authtoken.models import Token

from .models import Profile
from .serializers import ProfileSerializer


@api_view(["GET", "PUT", "PATCH"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def user_profile(request):

    profile, created = Profile.objects.get_or_create(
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

    if serializer.is_valid():

        if not request.user.check_password(
            serializer.validated_data["old_password"]
        ):
            return Response(
                {"old_password": ["Current password is incorrect."]},
                status=status.HTTP_400_BAD_REQUEST
            )

        request.user.set_password(
            serializer.validated_data["new_password"]
        )

        request.user.save()

        # Generate a fresh authentication token
        request.auth.delete()

        new_token = Token.objects.create(
            user=request.user
        )

        return Response({
            "message": "Password changed successfully.",
            "token": new_token.key
        })

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )