from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.authtoken.models import Token

from .models import Profile, NotificationPreference


class AccountsTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="TestPass@123"
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

    def test_registration(self):
        response = self.client.post("/api/auth/register/", {
            "username": "newuser",
            "full_name": "New User",
            "email": "new@example.com",
            "password": "NewUser@12345",
            "confirm_password": "NewUser@12345"
        })
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username="newuser").exists())
        self.assertTrue(Profile.objects.filter(user__username="newuser").exists())
        self.assertTrue(NotificationPreference.objects.filter(user__username="newuser").exists())

    def test_duplicate_username(self):
        response = self.client.post("/api/auth/register/", {
            "username": "testuser",
            "full_name": "Duplicate",
            "email": "other@example.com",
            "password": "NewUser@12345",
            "confirm_password": "NewUser@12345"
        })
        self.assertEqual(response.status_code, 400)

    def test_password_mismatch(self):
        response = self.client.post("/api/auth/register/", {
            "username": "anotheruser",
            "full_name": "Another User",
            "email": "another@example.com",
            "password": "NewUser@12345",
            "confirm_password": "WrongPass@123"
        })
        self.assertEqual(response.status_code, 400)

    def test_login_success(self):
        self.client.credentials()
        response = self.client.post("/api/auth/login/", {
            "username": "testuser",
            "password": "TestPass@123"
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.data)

    def test_login_failure(self):
        self.client.credentials()
        response = self.client.post("/api/auth/login/", {
            "username": "testuser",
            "password": "WrongPassword"
        })
        self.assertEqual(response.status_code, 400)

    def test_profile_get(self):
        response = self.client.get("/api/auth/profile/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["username"], "testuser")

    def test_profile_update(self):
        response = self.client.patch("/api/auth/profile/", {
            "full_name": "Kathir Vanan",
            "bio": "Full Stack Developer"
        })
        self.assertEqual(response.status_code, 200)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.full_name, "Kathir Vanan")

    def test_profile_requires_authentication(self):
        self.client.credentials()
        response = self.client.get("/api/auth/profile/")
        self.assertEqual(response.status_code, 401)

    def test_password_change(self):
        response = self.client.post("/api/auth/change-password/", {
            "old_password": "TestPass@123",
            "new_password": "ChangedPass@123",
            "confirm_password": "ChangedPass@123"
        })
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("ChangedPass@123"))

    def test_wrong_old_password(self):
        response = self.client.post("/api/auth/change-password/", {
            "old_password": "WrongPassword",
            "new_password": "ChangedPass@123",
            "confirm_password": "ChangedPass@123"
        })
        self.assertEqual(response.status_code, 400)

    def test_notification_get(self):
        response = self.client.get("/api/auth/notification-preferences/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("email_notifications", response.data)

    def test_notification_update(self):
        response = self.client.patch("/api/auth/notification-preferences/", {
            "email_notifications": False,
            "job_notifications": False
        })
        self.assertEqual(response.status_code, 200)
        preference = self.user.notification_preferences
        preference.refresh_from_db()
        self.assertFalse(preference.email_notifications)

    def test_notification_requires_authentication(self):
        self.client.credentials()
        response = self.client.get("/api/auth/notification-preferences/")
        self.assertEqual(response.status_code, 401)