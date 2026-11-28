from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase


class AuthenticationTests(APITestCase):

    def setUp(self):
        self.username = "test_user"
        self.password = "TestPassword2026!"

        self.user = User.objects.create_user(
            username=self.username,
            email="test@example.com",
            password=self.password,
        )

        self.token_url = "/api/auth/token/"
        self.refresh_url = "/api/auth/token/refresh/"
        self.profile_url = "/api/auth/me/"

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            self.token_url,
            {
                "username": self.username,
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_login_with_invalid_password(self):
        response = self.client.post(
            self.token_url,
            {
                "username": self.username,
                "password": "wrong_password",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_login_returns_jwt_tokens(self):
        response = self.client.post(
            self.token_url,
            {
                "username": self.username,
                "password": self.password,
            },
            format="json",
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_refresh_access_token(self):
        login_response = self.client.post(
            self.token_url,
            {
                "username": self.username,
                "password": self.password,
            },
            format="json",
        )

        response = self.client.post(
            self.refresh_url,
            {
                "refresh": login_response.data["refresh"],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)

    def test_profile_requires_authentication(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_user_can_access_profile(self):
        login_response = self.client.post(
            self.token_url,
            {
                "username": self.username,
                "password": self.password,
            },
            format="json",
        )

        access_token = login_response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["username"],
            self.username,
        )

        self.assertNotIn("password", response.data)