from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from .views import (
    register_user,
    user_profile,
    change_password,
    notification_preferences,
)


urlpatterns = [
    # Registration API
    path(
        "register/",
        register_user,
        name="register"
    ),

    # Login API
    path(
        "login/",
        obtain_auth_token,
        name="login"
    ),

    # Profile API
    path(
        "profile/",
        user_profile,
        name="user-profile"
    ),

    # Change Password API
    path(
        "change-password/",
        change_password,
        name="change-password"
    ),

    # Notification Preferences API
    path(
        "notification-preferences/",
        notification_preferences,
        name="notification-preferences"
    ),
]