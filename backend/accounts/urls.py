from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from .views import user_profile, change_password

urlpatterns = [
    path('login/', obtain_auth_token, name='login'),

    # Profile API
    path('profile/', user_profile, name='user-profile'),

    # Change Password API
    path(
        'change-password/',
        change_password,
        name='change-password'
    ),
]