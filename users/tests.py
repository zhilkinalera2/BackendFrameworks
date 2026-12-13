"""Тесты аутентификации."""
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import User


class AuthTests(APITestCase):
    """Регистрация, вход, выход."""

    payload = {
        "username": "student",
        "email": "student@example.com",
        "password": "Str0ng-pass-123",
    }

    def test_register_returns_token_without_password(self):
        """Регистрация выдаёт токен и не раскрывает пароль."""
        response = self.client.post(reverse("register"), self.payload)
        self.assertEqual(response.status_code, 201)
        self.assertIn("token", response.data)
        self.assertNotIn("password", response.data["user"])

    def test_role_cannot_be_chosen(self):
        """Нельзя зарегистрироваться администратором."""
        data = {**self.payload, "role": "admin"}
        self.client.post(reverse("register"), data)
        self.assertEqual(User.objects.get().role, User.Role.USER)

    def test_weak_password_and_duplicate_email(self):
        """Слабый пароль и занятый email отклоняются."""
        weak = {**self.payload, "password": "123"}
        response = self.client.post(reverse("register"), weak)
        self.assertEqual(response.status_code, 400)
        self.client.post(reverse("register"), self.payload)
        again = {**self.payload, "username": "other",
                 "email": "STUDENT@example.com"}
        response = self.client.post(reverse("register"), again)
        self.assertEqual(response.status_code, 400)

    def test_login_and_logout(self):
        """После выхода токен перестаёт действовать."""
        self.client.post(reverse("register"), self.payload)
        response = self.client.post(reverse("login"), self.payload)
        self.assertEqual(response.status_code, 200)
        token = response.data["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.post(reverse("logout")).status_code, 204)
        self.assertEqual(self.client.get(reverse("profile")).status_code, 401)
