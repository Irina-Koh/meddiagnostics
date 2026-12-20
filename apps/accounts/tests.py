"""Tests for registration and authentication."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_registration_creates_patient_and_logs_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "email": "new@example.com",
                "first_name": "Анна",
                "last_name": "Соколова",
                "patronymic": "Ивановна",
                "phone": "+7 900 123-45-67",
                "password1": "VeryStrongPass123!",
                "password2": "VeryStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(email="new@example.com")
        self.assertEqual(user.username, user.email)
        self.assertEqual(user.role, "patient")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_login_with_email(self):
        get_user_model().objects.create_user(
            email="login@example.com", password="StrongPass123!"
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "login@example.com", "password": "StrongPass123!"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:profile"))
