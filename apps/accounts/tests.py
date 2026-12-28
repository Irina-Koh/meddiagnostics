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

    def test_profile_email_change_keeps_username_in_sync(self):
        user = get_user_model().objects.create_user(
            email="old@example.com", password="StrongPass123!"
        )
        self.client.force_login(user)
        response = self.client.post(
            reverse("accounts:profile"),
            {
                "first_name": user.first_name,
                "last_name": user.last_name,
                "patronymic": user.patronymic,
                "email": "new-email@example.com",
                "phone": user.phone,
                "date_of_birth": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertEqual(user.email, "new-email@example.com")
        self.assertEqual(user.username, "new-email@example.com")
        self.client.logout()
        login = self.client.post(
            reverse("accounts:login"),
            {
                "username": "new-email@example.com",
                "password": "StrongPass123!",
            },
        )
        self.assertEqual(login.status_code, 302)
