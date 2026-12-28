"""Tests for public pages and the feedback form."""

import os
import subprocess
import sys

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.services.models import Service

from .models import ContactMessage, SiteSettings


class PublicPagesTests(TestCase):
    def setUp(self):
        self.settings = SiteSettings.load()

    def test_home_page(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.settings.hero_title)
        self.assertTemplateUsed(response, "home.html")

    def test_about_page(self):
        response = self.client.get(reverse("core:about"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Наши ценности")

    def test_contacts_page(self):
        response = self.client.get(reverse("core:contacts"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.settings.address)

    def test_seeded_services_have_reversible_urls(self):
        call_command("seed_demo", verbosity=0)
        for service in Service.objects.all():
            self.assertEqual(
                self.client.get(service.get_absolute_url()).status_code, 200
            )

    def test_feedback_form_saves_message(self):
        response = self.client.post(
            reverse("core:contacts"),
            {
                "name": "Мария",
                "email": "maria@example.com",
                "phone": "+7 900 000-00-00",
                "subject": "Вопрос",
                "message": "Как подготовиться к анализу?",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            ContactMessage.objects.filter(email="maria@example.com").exists()
        )


class AdminTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(
            email="admin@example.com", password="StrongPass123!"
        )
        self.client.force_login(self.admin)

    def test_admin_sections_open(self):
        urls = [
            "/admin/",
            "/admin/core/sitesettings/",
            "/admin/core/sitesettings/1/change/",
            "/admin/core/contactmessage/",
            "/admin/accounts/customuser/",
            "/admin/services/servicecategory/",
            "/admin/services/service/",
            "/admin/about/doctor/",
            "/admin/appointments/appointment/",
            "/admin/appointments/diagnosticresult/",
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url, follow=True).status_code, 200)


class SettingsTests(TestCase):
    def test_production_requires_secret_key(self):
        env = os.environ.copy()
        env["DEBUG"] = "0"
        env["SECRET_KEY"] = ""
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            env=env,
            cwd=settings.BASE_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SECRET_KEY", result.stderr)
